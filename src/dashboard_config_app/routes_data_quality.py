"""
Routes cho Data Quality Hub.

Tách thành blueprint riêng để giữ routes.py gốc gọn gàng.
Prefix: /dq/...
"""

from __future__ import annotations

from datetime import datetime
from functools import wraps
from pathlib import Path
from typing import List, Optional

from flask import (
    Blueprint,
    flash,
    redirect,
    render_template,
    request,
    session,
    send_file,
    url_for,
    jsonify,
)

from . import db
from .models import (
    DashboardConfig,
    DQCheckDefinition,
    DQRunBatch,
    DQRunResult,
)
from .dq_service import (
    run_checks_for_dashboard,
    generate_spec_markdown,
    save_spec_file,
    list_sql_files_for_dashboard,
    list_spec_files_for_dashboard,
    DQ_CHECKS_DIR,
    ELEMENTARY_REPORTS_DIR,
)
from .logging_helper import app_logger

dq_bp = Blueprint(
    "dq",
    __name__,
    url_prefix="/dq",
)


def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get("logged_in"):
            flash("Vui lòng đăng nhập để tiếp tục.", "warning")
            return redirect(url_for("dashboard_config_app.login", next=request.url))
        return f(*args, **kwargs)
    return decorated_function


# ---------------------------------------------------------------------------
# Hub overview
# ---------------------------------------------------------------------------

@dq_bp.route("/")
@login_required
def hub():
    """Trang tổng quan Data Quality Hub: danh sách dashboards + KPI cards."""
    dashboards = (
        DashboardConfig.query
        .filter_by(is_active=True)
        .order_by(DashboardConfig.code)
        .all()
    )

    stats = {}
    for dash in dashboards:
        code = dash.code
        check_count = DQCheckDefinition.query.filter_by(
            dashboard_code=code, is_active=True
        ).count()

        last_batch = (
            DQRunBatch.query
            .filter_by(dashboard_code=code)
            .order_by(DQRunBatch.started_at.desc())
            .first()
        )

        last_status = last_batch.status if last_batch else None
        last_run_at = last_batch.started_at if last_batch else None

        pass_count = 0
        warn_count = 0
        fail_count = 0
        if last_batch:
            for r in last_batch.results:
                if r.status == "pass":
                    pass_count += 1
                elif r.status == "warn":
                    warn_count += 1
                else:
                    fail_count += 1

        stats[code] = {
            "check_count": check_count,
            "last_status": last_status,
            "last_run_at": last_run_at,
            "pass_count": pass_count,
            "warn_count": warn_count,
            "fail_count": fail_count,
        }

    return render_template(
        "dq_hub.html",
        dashboards=dashboards,
        stats=stats,
    )


# ---------------------------------------------------------------------------
# Check list per dashboard
# ---------------------------------------------------------------------------

@dq_bp.route("/checks/<dashboard_code>")
@login_required
def check_list(dashboard_code: str):
    """Danh sách checks cho một dashboard."""
    checks = (
        DQCheckDefinition.query
        .filter_by(dashboard_code=dashboard_code)
        .order_by(DQCheckDefinition.is_active.desc(), DQCheckDefinition.id)
        .all()
    )

    batches = (
        DQRunBatch.query
        .filter_by(dashboard_code=dashboard_code)
        .order_by(DQRunBatch.started_at.desc())
        .limit(20)
        .all()
    )

    sql_files = list_sql_files_for_dashboard(dashboard_code)
    spec_files = list_spec_files_for_dashboard(dashboard_code)

    return render_template(
        "dq_check_list.html",
        dashboard_code=dashboard_code,
        checks=checks,
        batches=batches,
        sql_files=sql_files,
        spec_files=spec_files,
    )


# ---------------------------------------------------------------------------
# Check detail / edit
# ---------------------------------------------------------------------------

@dq_bp.route("/checks/<dashboard_code>/<int:check_id>", methods=["GET", "POST"])
@login_required
def check_detail(dashboard_code: str, check_id: int):
    """Xem/sửa chi tiết một check."""
    check = DQCheckDefinition.query.get_or_404(check_id)

    if request.method == "POST":
        check.check_name = request.form.get("check_name", check.check_name).strip()
        check.check_type = request.form.get("check_type", check.check_type).strip()
        check.severity = request.form.get("severity", check.severity).strip()
        check.owner = (request.form.get("owner") or "").strip() or None
        check.description = (request.form.get("description") or "").strip() or None
        check.source_table = (request.form.get("source_table") or "").strip() or None
        check.target_model = (request.form.get("target_model") or "").strip() or None
        check.grain = (request.form.get("grain") or "").strip() or None
        check.sql_file_path = (request.form.get("sql_file_path") or "").strip() or None
        check.is_active = bool(request.form.get("is_active"))

        db.session.commit()
        flash(f"Check '{check.check_name}' updated.", "success")
        return redirect(url_for("dq.check_detail", dashboard_code=dashboard_code, check_id=check_id))

    last_results = (
        DQRunResult.query
        .filter_by(check_definition_id=check_id)
        .order_by(DQRunResult.executed_at.desc())
        .limit(10)
        .all()
    )

    sql_content = None
    sql_path = None
    if check.sql_file_path:
        candidates = [
            Path(check.sql_file_path),
            DQ_CHECKS_DIR / dashboard_code / check.sql_file_path,
            DQ_CHECKS_DIR / check.sql_file_path,
        ]
        for c in candidates:
            if c.exists():
                sql_content = c.read_text(encoding="utf-8")
                sql_path = str(c)
                break

    return render_template(
        "dq_check_detail.html",
        dashboard_code=dashboard_code,
        check=check,
        last_results=last_results,
        sql_content=sql_content,
        sql_path=sql_path,
    )


# ---------------------------------------------------------------------------
# Create check
# ---------------------------------------------------------------------------

@dq_bp.route("/checks/<dashboard_code>/create", methods=["GET", "POST"])
@login_required
def create_check(dashboard_code: str):
    """Tạo check mới (form đơn giản, không phải wizard)."""
    if request.method == "POST":
        check = DQCheckDefinition(
            dashboard_code=dashboard_code,
            check_name=request.form.get("check_name", "").strip(),
            check_type=request.form.get("check_type", "reconciliation").strip(),
            severity=request.form.get("severity", "high").strip(),
            owner=(request.form.get("owner") or "").strip() or None,
            description=(request.form.get("description") or "").strip() or None,
            source_table=(request.form.get("source_table") or "").strip() or None,
            target_model=(request.form.get("target_model") or "").strip() or None,
            grain=(request.form.get("grain") or "").strip() or None,
            sql_file_path=(request.form.get("sql_file_path") or "").strip() or None,
            is_active=True,
        )
        db.session.add(check)
        db.session.commit()
        flash(f"Check '{check.check_name}' created.", "success")
        return redirect(url_for("dq.check_list", dashboard_code=dashboard_code))

    sql_files = list_sql_files_for_dashboard(dashboard_code)
    return render_template(
        "dq_create_check.html",
        dashboard_code=dashboard_code,
        sql_files=sql_files,
    )


# ---------------------------------------------------------------------------
# Run checks
# ---------------------------------------------------------------------------

@dq_bp.route("/run/<dashboard_code>", methods=["POST"])
@login_required
def run_all(dashboard_code: str):
    """Trigger chạy toàn bộ active checks cho dashboard."""
    selected_ids_str = request.form.getlist("check_ids")
    check_ids = [int(x) for x in selected_ids_str if x.isdigit()] or None

    batch = run_checks_for_dashboard(
        dashboard_code=dashboard_code,
        check_ids=check_ids,
        triggered_by="manual_ui",
        triggered_by_user=session.get("username"),
    )
    flash(
        f"Run completed: {batch.status} (batch #{batch.id})",
        "success" if batch.status == "success" else "warning",
    )
    return redirect(url_for("dq.run_detail", batch_id=batch.id))


# ---------------------------------------------------------------------------
# Run detail
# ---------------------------------------------------------------------------

@dq_bp.route("/runs/<int:batch_id>")
@login_required
def run_detail(batch_id: int):
    """Xem kết quả chi tiết một run batch."""
    batch = DQRunBatch.query.get_or_404(batch_id)
    results = (
        DQRunResult.query
        .filter_by(run_batch_id=batch_id)
        .order_by(DQRunResult.id)
        .all()
    )
    return render_template(
        "dq_run_detail.html",
        batch=batch,
        results=results,
    )


# ---------------------------------------------------------------------------
# Run history
# ---------------------------------------------------------------------------

@dq_bp.route("/runs")
@login_required
def run_history():
    """Lịch sử toàn bộ runs."""
    dashboard_code = request.args.get("dashboard_code", "").strip() or None
    limit = int(request.args.get("limit", "50"))

    query = DQRunBatch.query
    if dashboard_code:
        query = query.filter_by(dashboard_code=dashboard_code)
    batches = query.order_by(DQRunBatch.started_at.desc()).limit(limit).all()

    dashboard_codes = (
        db.session.query(DQCheckDefinition.dashboard_code)
        .distinct()
        .order_by(DQCheckDefinition.dashboard_code)
        .all()
    )
    dashboard_codes = [r[0] for r in dashboard_codes]

    return render_template(
        "dq_run_history.html",
        batches=batches,
        dashboard_code=dashboard_code,
        dashboard_codes=dashboard_codes,
        limit=limit,
    )


# ---------------------------------------------------------------------------
# Spec wizard
# ---------------------------------------------------------------------------

@dq_bp.route("/wizard/<dashboard_code>", methods=["GET", "POST"])
@login_required
def spec_wizard(dashboard_code: str):
    """
    Wizard 5 bước để tạo file markdown spec.
    Form thu thập thông tin → sinh file .spec.md + tạo check definition.
    """
    if request.method == "POST":
        form_data = {
            "dashboard_code": dashboard_code,
            "check_name": request.form.get("check_name", "").strip(),
            "check_type": request.form.get("check_type", "reconciliation").strip(),
            "severity": request.form.get("severity", "high").strip(),
            "owner": request.form.get("owner", "").strip(),
            "source_table": request.form.get("source_table", "").strip(),
            "target_model": request.form.get("target_model", "").strip(),
            "grain": request.form.get("grain", "").strip(),
            "compare_mode": request.form.get("compare_mode", "exact").strip(),
            "warn_abs": int(request.form.get("warn_abs", "0") or "0"),
            "fail_abs": int(request.form.get("fail_abs", "1") or "1"),
            "timeout_seconds": int(request.form.get("timeout_seconds", "600") or "600"),
            "fail_policy": request.form.get("fail_policy", "fail_closed").strip(),
            "business_context": request.form.get("business_context", "").strip(),
            "erp_logic": request.form.get("erp_logic", "").strip(),
            "source_value_columns": request.form.get("source_value_columns", "").strip(),
            "target_value_columns": request.form.get("target_value_columns", "").strip(),
            "source_filter": request.form.get("source_filter", "").strip(),
            "tolerance_pct": request.form.get("tolerance_pct", "").strip(),
            "null_handling": request.form.get("null_handling", "treat as mismatch").strip(),
            "sample_size": int(request.form.get("sample_size", "50") or "50"),
        }

        md_content = generate_spec_markdown(form_data)
        spec_path = save_spec_file(dashboard_code, form_data["check_name"], md_content)

        existing = DQCheckDefinition.query.filter_by(
            dashboard_code=dashboard_code,
            check_name=form_data["check_name"],
        ).first()

        if not existing:
            check = DQCheckDefinition(
                dashboard_code=dashboard_code,
                check_name=form_data["check_name"],
                check_type=form_data["check_type"],
                severity=form_data["severity"],
                owner=form_data["owner"] or None,
                description=form_data.get("business_context") or None,
                source_table=form_data["source_table"] or None,
                target_model=form_data["target_model"] or None,
                grain=form_data["grain"] or None,
                sql_file_path=f"{form_data['check_name']}.sql",
                spec_md_path=str(spec_path),
                config_json={
                    "warn_abs": form_data["warn_abs"],
                    "fail_abs": form_data["fail_abs"],
                    "timeout_seconds": form_data["timeout_seconds"],
                    "fail_policy": form_data["fail_policy"],
                    "compare_mode": form_data["compare_mode"],
                },
                is_active=False,
            )
            db.session.add(check)
            db.session.commit()

        app_logger.info(
            f"Spec file created: {spec_path}",
            dashboard_code=dashboard_code,
            section="dq_wizard",
        )

        flash(
            f"Spec file saved: {spec_path.name}. "
            f"Check '{form_data['check_name']}' registered (inactive until SQL file is generated by Agent).",
            "success",
        )
        return redirect(url_for("dq.check_list", dashboard_code=dashboard_code))

    return render_template(
        "dq_spec_wizard.html",
        dashboard_code=dashboard_code,
    )


# ---------------------------------------------------------------------------
# Delete check
# ---------------------------------------------------------------------------

@dq_bp.route("/checks/<dashboard_code>/<int:check_id>/delete", methods=["POST"])
@login_required
def delete_check(dashboard_code: str, check_id: int):
    check = DQCheckDefinition.query.get_or_404(check_id)
    name = check.check_name
    db.session.delete(check)
    db.session.commit()
    flash(f"Check '{name}' deleted.", "success")
    return redirect(url_for("dq.check_list", dashboard_code=dashboard_code))


# ---------------------------------------------------------------------------
# Serve Elementary report HTML
# ---------------------------------------------------------------------------

@dq_bp.route("/elementary/report/<int:batch_id>/<int:check_definition_id>")
@login_required
def serve_elementary_report(batch_id: int, check_definition_id: int):
    """
    Phục vụ file HTML report sinh từ `edr report`.
    File naming được chuẩn hoá trong dq_service._run_elementary.
    """
    file_name = f"batch_{batch_id}_check_{check_definition_id}.html"
    file_path = ELEMENTARY_REPORTS_DIR / file_name
    if not file_path.exists():
        flash("Elementary report not found on disk.", "warning")
        return redirect(url_for("dq.run_history"))

    return send_file(str(file_path), mimetype="text/html")
