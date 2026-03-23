"""
Data Quality Hub - service layer.

Chạy các loại check (dbt test, reconciliation SQL, freshness) và lưu kết quả.
Tách biệt execution logic khỏi routes để có thể gọi từ cả UI lẫn Airflow.
"""

from __future__ import annotations

import json
import os
import subprocess
import time
import traceback
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import psycopg2
from sqlalchemy import text

from config.dashboard_pg_env import resolve_dashboard_pg_settings

from . import db
from .models import (
    DQCheckDefinition,
    DQRunBatch,
    DQRunResult,
)
from .logging_helper import app_logger

DQ_CHECKS_DIR = Path(__file__).resolve().parents[1] / "config" / "dq_checks"

DBT_PROJECT_DIR = os.getenv(
    "DQ_DBT_PROJECT_DIR",
    str(Path(__file__).resolve().parents[2] / "dbt_project"),
)
DBT_PROFILES_DIR = os.getenv(
    "DQ_DBT_PROFILES_DIR",
    str(Path(DBT_PROJECT_DIR) / "profiles"),
)
DBT_TARGET = os.getenv("DQ_DBT_TARGET", "prod")

# Directory lưu HTML report của Elementary OSS (edr report).
# File sẽ được phục vụ qua route /dq/elementary/report/...
ELEMENTARY_REPORTS_DIR = Path(__file__).resolve().parents[2] / "elementary_reports"
EDR_TARGET_DIR = ELEMENTARY_REPORTS_DIR / "edr_target"

# edr CLI cần một dbt profile name = 'elementary' trong profiles.yml.
# Mặc định dùng ~/.dbt nhưng có thể override qua env var.
EDR_PROFILES_DIR = os.getenv("EDR_PROFILES_DIR", str(Path.home() / ".dbt"))


def _get_dwh_conn():
    s = resolve_dashboard_pg_settings()
    host = os.getenv("AUDIT_PG_HOST") or s.host
    port = int(os.getenv("AUDIT_PG_PORT") or str(s.port))
    dbname = os.getenv("AUDIT_PG_DB") or s.dbname
    user = os.getenv("AUDIT_PG_USER") or s.user
    password = os.getenv("AUDIT_PG_PASSWORD") or s.password
    return psycopg2.connect(host=host, port=port, dbname=dbname, user=user, password=password)


# ---------------------------------------------------------------------------
# Run orchestration
# ---------------------------------------------------------------------------

def run_checks_for_dashboard(
    dashboard_code: str,
    check_ids: Optional[List[int]] = None,
    triggered_by: str = "manual_ui",
    triggered_by_user: Optional[str] = None,
) -> DQRunBatch:
    """
    Chạy tất cả (hoặc một số) active checks cho dashboard và lưu kết quả.
    """
    batch = DQRunBatch(
        dashboard_code=dashboard_code,
        triggered_by=triggered_by,
        triggered_by_user=triggered_by_user,
        status="running",
        started_at=datetime.utcnow(),
    )
    db.session.add(batch)
    db.session.commit()

    query = DQCheckDefinition.query.filter_by(
        dashboard_code=dashboard_code,
        is_active=True,
    )
    if check_ids:
        query = query.filter(DQCheckDefinition.id.in_(check_ids))
    checks = query.order_by(DQCheckDefinition.id).all()

    overall_status = "success"

    for check in checks:
        try:
            result = _execute_check(check, batch.id)
            if result.status in ("fail", "error"):
                overall_status = "failed"
            elif result.status == "warn" and overall_status == "success":
                overall_status = "warning"
        except Exception as exc:
            app_logger.error(
                f"Check {check.check_name} failed with exception",
                dashboard_code=dashboard_code,
                section="dq_runner",
                exc_info=exc,
            )
            err_result = DQRunResult(
                run_batch_id=batch.id,
                check_definition_id=check.id,
                check_name=check.check_name,
                check_type=check.check_type,
                severity=check.severity,
                status="error",
                error_message=traceback.format_exc()[:2000],
                executed_at=datetime.utcnow(),
            )
            db.session.add(err_result)
            db.session.commit()
            overall_status = "failed"

    batch.status = overall_status
    batch.ended_at = datetime.utcnow()
    db.session.commit()
    return batch


def _execute_check(check: DQCheckDefinition, batch_id: int) -> DQRunResult:
    """Dispatch thực thi theo check_type."""
    runners = {
        "reconciliation": _run_reconciliation_sql,
        "dbt_test": _run_dbt_test,
        "freshness": _run_freshness_check,
        "elementary": _run_elementary,
    }
    runner = runners.get(check.check_type, _run_reconciliation_sql)
    return runner(check, batch_id)


# ---------------------------------------------------------------------------
# Runner: Reconciliation SQL
# ---------------------------------------------------------------------------

def _run_reconciliation_sql(check: DQCheckDefinition, batch_id: int) -> DQRunResult:
    t0 = time.time()

    sql_path = _resolve_sql_path(check)
    if not sql_path or not sql_path.exists():
        return _save_result(
            batch_id, check, "error",
            error_message=f"SQL file not found: {check.sql_file_path}",
            duration_ms=int((time.time() - t0) * 1000),
        )

    sql_text = sql_path.read_text(encoding="utf-8")

    conn = _get_dwh_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(sql_text)
            columns = [desc[0] for desc in cur.description] if cur.description else []
            rows = cur.fetchall()
    except Exception as exc:
        conn.close()
        return _save_result(
            batch_id, check, "error",
            error_message=str(exc)[:2000],
            duration_ms=int((time.time() - t0) * 1000),
        )
    finally:
        conn.close()

    mismatch_count = len(rows)
    sample_rows = [dict(zip(columns, row)) for row in rows[:50]]

    # Tính source/target counts nếu có cột tương ứng
    source_count = None
    target_count = None
    if sample_rows:
        if "source_value" in columns and "target_value" in columns:
            source_count = sum(1 for r in rows if r[columns.index("source_value")] is not None)
            target_count = sum(1 for r in rows if r[columns.index("target_value")] is not None)

    config = check.config_json or {}
    warn_threshold = config.get("warn_abs", 0)
    fail_threshold = config.get("fail_abs", 1)

    if mismatch_count == 0:
        status = "pass"
    elif mismatch_count <= warn_threshold:
        status = "pass"
    elif mismatch_count <= fail_threshold:
        status = "warn"
    else:
        status = "fail"

    # Serialize sample rows (convert non-serializable types)
    for row in sample_rows:
        for k, v in row.items():
            if isinstance(v, (datetime,)):
                row[k] = v.isoformat()
            elif not isinstance(v, (str, int, float, bool, type(None), list, dict)):
                row[k] = str(v)

    return _save_result(
        batch_id, check, status,
        source_count=source_count,
        target_count=target_count,
        mismatch_count=mismatch_count,
        mismatch_pct=round(mismatch_count / max(source_count or 1, 1) * 100, 2) if source_count else None,
        sample_rows_json=sample_rows,
        duration_ms=int((time.time() - t0) * 1000),
    )


def _resolve_sql_path(check: DQCheckDefinition) -> Optional[Path]:
    if not check.sql_file_path:
        return None
    p = Path(check.sql_file_path)
    if p.is_absolute() and p.exists():
        return p
    candidate = DQ_CHECKS_DIR / check.dashboard_code / check.sql_file_path
    if candidate.exists():
        return candidate
    candidate2 = DQ_CHECKS_DIR / check.sql_file_path
    if candidate2.exists():
        return candidate2
    return None


# ---------------------------------------------------------------------------
# Runner: dbt test
# ---------------------------------------------------------------------------

def _run_dbt_test(check: DQCheckDefinition, batch_id: int) -> DQRunResult:
    t0 = time.time()

    config = check.config_json or {}
    selector = config.get("dbt_select", check.target_model or "")
    if not selector:
        return _save_result(
            batch_id, check, "error",
            error_message="dbt_select not configured",
            duration_ms=int((time.time() - t0) * 1000),
        )

    cmd = [
        "dbt", "test",
        "--profiles-dir", DBT_PROFILES_DIR,
        "--project-dir", DBT_PROJECT_DIR,
        "--target", DBT_TARGET,
        "--select", selector,
        "--output", "json",
    ]

    try:
        proc = subprocess.run(
            cmd, capture_output=True, text=True,
            timeout=int(config.get("timeout_seconds", 600)),
        )
    except subprocess.TimeoutExpired:
        return _save_result(
            batch_id, check, "error",
            error_message="dbt test timed out",
            duration_ms=int((time.time() - t0) * 1000),
        )

    summary: Dict[str, Any] = {
        "returncode": proc.returncode,
        "stdout_tail": (proc.stdout or "")[-2000:],
        "stderr_tail": (proc.stderr or "")[-1000:],
    }

    # Parse run_results.json
    run_results_path = Path(DBT_PROJECT_DIR) / "target" / "run_results.json"
    test_pass = 0
    test_warn = 0
    test_fail = 0
    test_error = 0

    if run_results_path.exists():
        try:
            rr = json.loads(run_results_path.read_text(encoding="utf-8"))
            for r in rr.get("results", []):
                s = r.get("status", "")
                if s == "pass":
                    test_pass += 1
                elif s == "warn":
                    test_warn += 1
                elif s == "fail":
                    test_fail += 1
                else:
                    test_error += 1
            summary["test_pass"] = test_pass
            summary["test_warn"] = test_warn
            summary["test_fail"] = test_fail
            summary["test_error"] = test_error
        except Exception:
            pass

    if test_fail > 0 or test_error > 0:
        status = "fail"
    elif test_warn > 0:
        status = "warn"
    elif proc.returncode != 0:
        status = "error"
    else:
        status = "pass"

    return _save_result(
        batch_id, check, status,
        mismatch_count=test_fail + test_error,
        summary_json=summary,
        duration_ms=int((time.time() - t0) * 1000),
        error_message=summary.get("stderr_tail") if status == "error" else None,
    )


# ---------------------------------------------------------------------------
# Runner: Elementary (OSS) - update elementary tables + generate report UI
# ---------------------------------------------------------------------------

def _run_elementary(check: DQCheckDefinition, batch_id: int) -> DQRunResult:
    """
    Flow Elementary OSS chuẩn hoá (theo tài liệu):
      1) Chạy `dbt test` scope theo selector để tạo/refresh dbt test results
      2) Chạy `dbt run --select elementary` để cập nhật các bảng elementary
      3) Chạy `edr report --select last_invocation` để generate HTML report UI
    """
    t0 = time.time()
    config = check.config_json or {}

    # Selector dùng cho dbt test. Ưu tiên config_json -> nếu không có thì dùng target_model.
    selector = config.get("dbt_select") or check.target_model or ""
    if not selector:
        return _save_result(
            batch_id,
            check,
            "error",
            error_message="elementary check requires dbt_select (or set target_model as dbt selector)",
            duration_ms=int((time.time() - t0) * 1000),
        )

    timeout_seconds = int(config.get("timeout_seconds", 600))

    # 1) dbt test
    cmd_test = [
        "dbt",
        "test",
        "--profiles-dir",
        DBT_PROFILES_DIR,
        "--project-dir",
        DBT_PROJECT_DIR,
        "--target",
        DBT_TARGET,
        "--select",
        selector,
        "--output",
        "json",
    ]

    try:
        proc_test = subprocess.run(
            cmd_test,
            capture_output=True,
            text=True,
            timeout=timeout_seconds,
        )
    except subprocess.TimeoutExpired:
        return _save_result(
            batch_id,
            check,
            "error",
            error_message="dbt test (elementary) timed out",
            duration_ms=int((time.time() - t0) * 1000),
        )
    except FileNotFoundError as exc:
        return _save_result(
            batch_id,
            check,
            "error",
            error_message=f"dbt not found: {exc}",
            duration_ms=int((time.time() - t0) * 1000),
        )

    summary: Dict[str, Any] = {
        "dbt_test_returncode": proc_test.returncode,
        "dbt_test_stdout_tail": (proc_test.stdout or "")[-2000:],
        "dbt_test_stderr_tail": (proc_test.stderr or "")[-1000:],
    }

    # Parse run_results.json (dbt writes this file in target/)
    run_results_path = Path(DBT_PROJECT_DIR) / "target" / "run_results.json"
    test_pass = 0
    test_warn = 0
    test_fail = 0
    test_error = 0

    if run_results_path.exists():
        try:
            rr = json.loads(run_results_path.read_text(encoding="utf-8"))
            for r in rr.get("results", []):
                s = r.get("status", "")
                if s == "pass":
                    test_pass += 1
                elif s == "warn":
                    test_warn += 1
                elif s == "fail":
                    test_fail += 1
                else:
                    test_error += 1
        except Exception:
            # Best-effort parsing: nếu parse fail thì vẫn fallback theo returncode
            pass

    summary.update(
        {
            "test_pass": test_pass,
            "test_warn": test_warn,
            "test_fail": test_fail,
            "test_error": test_error,
        }
    )

    status_test = (
        "fail"
        if (test_fail > 0 or test_error > 0)
        else "warn"
        if test_warn > 0
        else "error"
        if proc_test.returncode != 0
        else "pass"
    )

    mismatch_count = test_fail + test_error

    # 2) Update elementary tables
    cmd_run_elementary = [
        "dbt",
        "run",
        "--profiles-dir",
        DBT_PROFILES_DIR,
        "--project-dir",
        DBT_PROJECT_DIR,
        "--target",
        DBT_TARGET,
        "--select",
        "elementary",
    ]
    try:
        proc_run_elementary = subprocess.run(
            cmd_run_elementary,
            capture_output=True,
            text=True,
            timeout=timeout_seconds,
        )
    except subprocess.TimeoutExpired:
        return _save_result(
            batch_id,
            check,
            "error",
            error_message="dbt run --select elementary timed out",
            mismatch_count=mismatch_count,
            summary_json=summary,
            duration_ms=int((time.time() - t0) * 1000),
        )
    except FileNotFoundError as exc:
        return _save_result(
            batch_id,
            check,
            "error",
            error_message=f"dbt not found while running elementary: {exc}",
            mismatch_count=mismatch_count,
            summary_json=summary,
            duration_ms=int((time.time() - t0) * 1000),
        )

    summary["elementary_dbt_run_returncode"] = proc_run_elementary.returncode
    summary["elementary_dbt_run_stdout_tail"] = (proc_run_elementary.stdout or "")[-2000:]
    summary["elementary_dbt_run_stderr_tail"] = (proc_run_elementary.stderr or "")[-1000:]

    if proc_run_elementary.returncode != 0:
        return _save_result(
            batch_id,
            check,
            "error",
            error_message="dbt run --select elementary failed",
            mismatch_count=mismatch_count,
            summary_json=summary,
            duration_ms=int((time.time() - t0) * 1000),
        )

    # 3) Generate Elementary report UI (edr report)
    ELEMENTARY_REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    EDR_TARGET_DIR.mkdir(parents=True, exist_ok=True)

    report_file_name = f"batch_{batch_id}_check_{check.id}.html"
    report_file_path = ELEMENTARY_REPORTS_DIR / report_file_name

    cmd_edr_report = [
        "edr",
        "report",
        "--select",
        "last_invocation",
        "--file-path",
        str(report_file_path),
        "--target-path",
        str(EDR_TARGET_DIR),
        "--project-dir",
        str(DBT_PROJECT_DIR),
        "--profiles-dir",
        str(EDR_PROFILES_DIR),
    ]

    try:
        proc_edr = subprocess.run(
            cmd_edr_report,
            capture_output=True,
            text=True,
            timeout=timeout_seconds,
        )
    except subprocess.TimeoutExpired:
        summary["edr_report_error"] = "edr report timed out"
        return _save_result(
            batch_id,
            check,
            "error",
            error_message="edr report timed out",
            mismatch_count=mismatch_count,
            summary_json=summary,
            duration_ms=int((time.time() - t0) * 1000),
        )
    except FileNotFoundError as exc:
        summary["edr_report_error"] = f"edr not found: {exc}"
        return _save_result(
            batch_id,
            check,
            "error",
            error_message=f"edr not found: {exc}",
            mismatch_count=mismatch_count,
            summary_json=summary,
            duration_ms=int((time.time() - t0) * 1000),
        )

    summary["edr_report_returncode"] = proc_edr.returncode
    summary["edr_report_stdout_tail"] = (proc_edr.stdout or "")[-2000:]
    summary["edr_report_stderr_tail"] = (proc_edr.stderr or "")[-1000:]

    report_ready = report_file_path.exists() and report_file_path.stat().st_size > 0
    summary["elementary_report_file"] = report_file_name
    summary["elementary_report_ready"] = report_ready

    final_status = status_test
    if not report_ready:
        final_status = "error"

    return _save_result(
        batch_id,
        check,
        final_status,
        mismatch_count=mismatch_count,
        mismatch_pct=None,
        summary_json=summary,
        duration_ms=int((time.time() - t0) * 1000),
        error_message=summary.get("edr_report_stderr_tail") if final_status == "error" else None,
    )


# ---------------------------------------------------------------------------
# Runner: Freshness
# ---------------------------------------------------------------------------

def _run_freshness_check(check: DQCheckDefinition, batch_id: int) -> DQRunResult:
    """
    Kiểm tra freshness bằng cách query max timestamp từ audit_task_execution
    cho DAG/task liên quan đến dashboard.
    """
    t0 = time.time()
    config = check.config_json or {}
    dag_id = config.get("dag_id", "")
    max_lag_minutes = config.get("max_lag_minutes", 120)

    if not dag_id:
        return _save_result(
            batch_id, check, "error",
            error_message="dag_id not configured for freshness check",
            duration_ms=int((time.time() - t0) * 1000),
        )

    sql_query = text("""
        SELECT MAX(end_date) AS last_success
        FROM dbo.audit_task_execution
        WHERE dag_id = :dag_id AND state = 'success'
    """)
    try:
        row = db.session.execute(sql_query, {"dag_id": dag_id}).mappings().first()
    except Exception as exc:
        return _save_result(
            batch_id, check, "error",
            error_message=str(exc)[:2000],
            duration_ms=int((time.time() - t0) * 1000),
        )

    last_success = row["last_success"] if row else None
    now = datetime.utcnow()

    if last_success is None:
        return _save_result(
            batch_id, check, "fail",
            error_message="No successful run found",
            summary_json={"dag_id": dag_id, "last_success": None},
            duration_ms=int((time.time() - t0) * 1000),
        )

    lag_minutes = (now - last_success).total_seconds() / 60.0
    status = "pass" if lag_minutes <= max_lag_minutes else "fail"

    return _save_result(
        batch_id, check, status,
        summary_json={
            "dag_id": dag_id,
            "last_success": last_success.isoformat(),
            "lag_minutes": round(lag_minutes, 1),
            "threshold_minutes": max_lag_minutes,
        },
        duration_ms=int((time.time() - t0) * 1000),
    )


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _save_result(
    batch_id: int,
    check: DQCheckDefinition,
    status: str,
    *,
    source_count: Optional[int] = None,
    target_count: Optional[int] = None,
    mismatch_count: Optional[int] = None,
    mismatch_pct: Optional[float] = None,
    duration_ms: int = 0,
    error_message: Optional[str] = None,
    summary_json: Optional[Dict] = None,
    sample_rows_json: Optional[List] = None,
) -> DQRunResult:
    result = DQRunResult(
        run_batch_id=batch_id,
        check_definition_id=check.id,
        check_name=check.check_name,
        check_type=check.check_type,
        severity=check.severity,
        status=status,
        source_count=source_count,
        target_count=target_count,
        mismatch_count=mismatch_count,
        mismatch_pct=mismatch_pct,
        duration_ms=duration_ms,
        error_message=error_message,
        summary_json=summary_json,
        sample_rows_json=sample_rows_json,
        executed_at=datetime.utcnow(),
    )
    db.session.add(result)
    db.session.commit()
    return result


# ---------------------------------------------------------------------------
# Spec markdown generator (wizard output)
# ---------------------------------------------------------------------------

def generate_spec_markdown(form_data: Dict[str, Any]) -> str:
    """
    Sinh nội dung file markdown spec từ form wizard.
    File này sẽ được Agent đọc để generate SQL check.
    """
    lines = [
        "---",
        f"dashboard_code: {form_data.get('dashboard_code', '')}",
        f"check_name: {form_data.get('check_name', '')}",
        f"check_type: {form_data.get('check_type', 'reconciliation')}",
        f"severity: {form_data.get('severity', 'high')}",
        f"owner: {form_data.get('owner', '')}",
        f"source_table: {form_data.get('source_table', '')}",
        f"target_model: {form_data.get('target_model', '')}",
        f"grain: {form_data.get('grain', '')}",
        f"compare_mode: {form_data.get('compare_mode', 'exact')}",
        "threshold:",
        f"  warn_abs: {form_data.get('warn_abs', 0)}",
        f"  fail_abs: {form_data.get('fail_abs', 1)}",
        "runtime:",
        f"  timeout_seconds: {form_data.get('timeout_seconds', 600)}",
        f"  fail_policy: {form_data.get('fail_policy', 'fail_closed')}",
        "---",
        "",
        "## Business Context",
        form_data.get("business_context", "(Mô tả ngắn metric/KPI cần kiểm tra)"),
        "",
        "## ERP Logic (natural language)",
        form_data.get("erp_logic", "(Mô tả cách ERP tính metric này)"),
        "",
        "## Source Mapping",
        f"- Raw table(s): `{form_data.get('source_table', '')}`",
        f"- Key column(s): `{form_data.get('grain', '')}`",
        f"- Value column(s): `{form_data.get('source_value_columns', '')}`",
        f"- Filter: {form_data.get('source_filter', 'N/A')}",
        "",
        "## Target Mapping",
        f"- Mart model: `{form_data.get('target_model', '')}`",
        f"- Key column(s): `{form_data.get('grain', '')}`",
        f"- Value column(s): `{form_data.get('target_value_columns', '')}`",
        "",
        "## Compare Rules",
        f"- Mode: {form_data.get('compare_mode', 'exact')}",
        f"- Tolerance: {form_data.get('tolerance_pct', 'N/A')}",
        f"- NULL handling: {form_data.get('null_handling', 'treat as mismatch')}",
        f"- Sample size: {form_data.get('sample_size', 50)}",
        "",
        "## Output Contract",
        "Query MUST return only mismatched rows with columns:",
        "- `grain_key`",
        "- `source_value`",
        "- `target_value`",
        "- `delta`",
        "- `delta_pct`",
        "",
        "## Agent Instructions",
        "Generate a PostgreSQL SQL file that:",
        f"1. CTE `source`: query from `{form_data.get('source_table', 'cdc.*')}` using ERP-equivalent logic",
        f"2. CTE `target`: query from `{form_data.get('target_model', '')}`",
        "3. CTE `comparison`: FULL OUTER JOIN on grain, calculate delta",
        "4. Final SELECT: only rows where delta != 0 or NULL mismatch",
        f"5. Save to: `config/dq_checks/{form_data.get('dashboard_code', '')}/{form_data.get('check_name', '')}.sql`",
    ]
    return "\n".join(lines)


def save_spec_file(dashboard_code: str, check_name: str, content: str) -> Path:
    """Lưu file markdown spec vào folder chuẩn."""
    spec_dir = DQ_CHECKS_DIR / dashboard_code
    spec_dir.mkdir(parents=True, exist_ok=True)
    file_path = spec_dir / f"{check_name}.spec.md"
    file_path.write_text(content, encoding="utf-8")
    return file_path


def list_sql_files_for_dashboard(dashboard_code: str) -> List[str]:
    """Liệt kê các file .sql check đã có cho dashboard."""
    check_dir = DQ_CHECKS_DIR / dashboard_code
    if not check_dir.is_dir():
        return []
    return sorted(f.name for f in check_dir.glob("*.sql"))


def list_spec_files_for_dashboard(dashboard_code: str) -> List[str]:
    """Liệt kê các file .spec.md cho dashboard."""
    check_dir = DQ_CHECKS_DIR / dashboard_code
    if not check_dir.is_dir():
        return []
    return sorted(f.name for f in check_dir.glob("*.spec.md"))
