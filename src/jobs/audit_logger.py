"""
Audit logger utility for Airflow tasks.

Mục tiêu:
- Lưu lại log execution của các task quan trọng (Airbyte, dbt, Power BI) vào Postgres DWH.
- Tạo nền tảng cho các cơ chế:
  + Kiểm tra last successful sync để quyết định skip/trigger Airbyte.
  + Phân tích tần suất, thời gian chạy, lỗi theo DAG/task/source.

Thiết kế bảng:
- dbo.audit_task_execution
  - id                BIGSERIAL PK
  - dag_id            TEXT
  - task_id           TEXT
  - run_id            TEXT
  - execution_date    TIMESTAMPTZ
  - try_number        INTEGER
  - state             TEXT          (success / failed / skipped / ...)
  - start_date        TIMESTAMPTZ
  - end_date          TIMESTAMPTZ
  - duration_seconds  DOUBLE PRECISION
  - operator          TEXT          (class name của operator)
  - extra_json        JSONB NULL    (chứa thông tin bổ sung: connection_id, dataset_id, ...)
  - created_at        TIMESTAMPTZ   DEFAULT now()

Env config (có default):
- AUDIT_PG_HOST      (default: 172.17.90.120)
- AUDIT_PG_PORT      (default: 5432)
- AUDIT_PG_DB        (default: postgres)
- AUDIT_PG_USER      (default: postgres)
- AUDIT_PG_PASSWORD  (default: postgres)
- AUDIT_PG_SCHEMA    (default: dbo)
- AUDIT_PG_TABLE     (default: audit_task_execution)
"""

from __future__ import annotations

import json
import os
from typing import Any, Dict

import psycopg2
from psycopg2 import sql
from airflow.utils.context import Context


def _get_audit_pg_conn():
    host = os.getenv("AUDIT_PG_HOST", "172.17.90.120")
    port = int(os.getenv("AUDIT_PG_PORT", "5432"))
    db = os.getenv("AUDIT_PG_DB", "postgres")
    user = os.getenv("AUDIT_PG_USER", "postgres")
    password = os.getenv("AUDIT_PG_PASSWORD", "postgres")

    return psycopg2.connect(
        host=host,
        port=port,
        dbname=db,
        user=user,
        password=password,
    )


def _ensure_audit_table(cur, schema: str, table: str) -> None:
    """
    Tạo schema/table audit nếu chưa tồn tại.
    """
    cur.execute(
        sql.SQL("CREATE SCHEMA IF NOT EXISTS {}").format(sql.Identifier(schema))
    )

    cur.execute(
        sql.SQL(
            """
            CREATE TABLE IF NOT EXISTS {}.{} (
                id                BIGSERIAL PRIMARY KEY,
                dag_id            TEXT,
                task_id           TEXT,
                run_id            TEXT,
                execution_date    TIMESTAMPTZ,
                try_number        INTEGER,
                state             TEXT,
                start_date        TIMESTAMPTZ,
                end_date          TIMESTAMPTZ,
                duration_seconds  DOUBLE PRECISION,
                operator          TEXT,
                extra_json        JSONB,
                created_at        TIMESTAMPTZ DEFAULT now()
            )
            """
        ).format(sql.Identifier(schema), sql.Identifier(table))
    )


def _build_extra_from_context(context: Context) -> Dict[str, Any]:
    """
    Trích một số thông tin hữu ích từ context để lưu kèm.
    Có thể mở rộng dễ dàng trong tương lai.
    """
    extra: Dict[str, Any] = {}

    ti = context.get("task_instance")
    task = context.get("task")

    # Với AirbyteTriggerSyncOperator: lưu connection_id nếu có
    try:
        if task and hasattr(task, "connection_id"):
            extra["airbyte_connection_id"] = getattr(task, "connection_id", None)
    except Exception:
        pass

    # Với Power BI / dbt có thể thêm sau (vd dataset_id, project_dir, ...)

    # Thêm logical_date (UTC) dạng string cho dễ query JSON
    logical_date = context.get("logical_date") or context.get("execution_date")
    if logical_date is not None:
        try:
            extra["logical_date"] = logical_date.isoformat()
        except Exception:
            extra["logical_date"] = str(logical_date)

    # Run type (scheduled, manual, backfill, ...)
    dag_run = context.get("dag_run")
    if dag_run is not None:
        extra["run_type"] = getattr(dag_run, "run_type", None)

    # Task instance state tại thời điểm callback (có thể khác state final)
    if ti is not None:
        extra["task_state"] = getattr(ti, "state", None)

    return extra


def _insert_audit_row(context: Context, state: str) -> None:
    """
    Ghi một dòng audit cho task hiện tại.
    """
    ti = context.get("task_instance")
    task = context.get("task")
    dag = context.get("dag")
    dag_run = context.get("dag_run")

    dag_id = dag.dag_id if dag else None
    task_id = ti.task_id if ti else (task.task_id if task else None)
    run_id = dag_run.run_id if dag_run else None

    execution_date = (
        context.get("logical_date") or context.get("execution_date") or None
    )
    try_number = getattr(ti, "try_number", None) if ti else None

    start_date = getattr(ti, "start_date", None) if ti else None
    end_date = getattr(ti, "end_date", None) if ti else None

    duration_seconds = None
    if start_date and end_date:
        try:
            duration_seconds = (end_date - start_date).total_seconds()
        except Exception:
            duration_seconds = None

    operator = task.__class__.__name__ if task else None

    extra = _build_extra_from_context(context)

    schema = os.getenv("AUDIT_PG_SCHEMA", "dbo")
    table = os.getenv("AUDIT_PG_TABLE", "audit_task_execution")

    conn = _get_audit_pg_conn()
    try:
        with conn:
            with conn.cursor() as cur:
                _ensure_audit_table(cur, schema=schema, table=table)
                cur.execute(
                    sql.SQL(
                        """
                        INSERT INTO {}.{} (
                            dag_id,
                            task_id,
                            run_id,
                            execution_date,
                            try_number,
                            state,
                            start_date,
                            end_date,
                            duration_seconds,
                            operator,
                            extra_json
                        )
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                        """
                    ).format(sql.Identifier(schema), sql.Identifier(table)),
                    [
                        dag_id,
                        task_id,
                        run_id,
                        execution_date,
                        try_number,
                        state,
                        start_date,
                        end_date,
                        duration_seconds,
                        operator,
                        json.dumps(extra) if extra else None,
                    ],
                )
    finally:
        conn.close()


def audit_on_task_success(context: Context) -> None:
    """
    Callback cho on_success_callback của task.
    Ghi một dòng audit với state="success".
    """
    _insert_audit_row(context, state="success")


def audit_on_task_failure(context: Context) -> None:
    """
    Callback cho on_failure_callback của task.
    Ghi một dòng audit với state="failed".
    """
    _insert_audit_row(context, state="failed")

