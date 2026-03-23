from __future__ import annotations

import os
from pathlib import Path

from pendulum import datetime
from airflow.decorators import dag
from airflow.operators.python import PythonOperator

from jobs.export_airbyte_ingestion_tables import (
    _list_connections_raw,
    _list_sources_map,
    build_ingestion_rows,
    upsert_ingestion_tables_to_postgres,
)
from jobs.audit_logger import audit_on_task_success, audit_on_task_failure


def _load_env_file(path: str) -> None:
    """
    Load các biến môi trường từ file .env dạng:
      export KEY=value
    
    Force override các biến đã tồn tại (dùng os.environ[key] = val thay vì setdefault).
    """
    p = Path(path)
    if not p.is_file():
        import logging
        logging.warning(f"Env file not found: {path}")
        return
    
    import logging
    logging.info(f"Loading env from: {path}")
    
    loaded_count = 0
    for raw in p.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if not line.startswith("export "):
            continue
        try:
            _, rest = line.split("export ", 1)
            if "=" not in rest:
                continue
            key, val = rest.split("=", 1)
            key = key.strip()
            val = val.strip().strip('"').strip("'")
            if key:
                # Force override (không dùng setdefault để đảm bảo ghi đè giá trị cũ)
                os.environ[key] = val
                loaded_count += 1
        except Exception as e:
            logging.warning(f"Error parsing line '{line}': {e}")
            continue
    
    logging.info(f"Loaded {loaded_count} environment variables from {path}")


@dag(
    dag_id="flow_export_airbyte_ingestion_tables",
    start_date=datetime(2026, 1, 1),
    schedule_interval=None,  # chỉ chạy khi trigger thủ công
    catchup=False,
    tags=["maintenance", "metadata", "airbyte"],
)
def export_airbyte_ingestion_tables_dag():
    """
    DAG maintenance: Export chi tiết ingestion (stream-level) của Airbyte connections
    vào bảng Postgres `dbo.airbyte_ingestion_tables` (overwrite mode).

    Bọc lại logic trong `jobs.export_airbyte_ingestion_tables`:
      - Lấy danh sách connections (chỉ bật/active) & sources từ Airbyte.
      - Build ingestion rows cho từng stream.
      - Ghi (TRUNCATE + INSERT) vào bảng `dbo.airbyte_ingestion_tables`.
    """

    def _run_export_airbyte_ingestion_tables(**context):
        import logging
        
        # Xác định đường dẫn workspace root (từ vị trí file DAG).
        # Trong container Airflow: __file__ ~ /opt/airflow/dags/flow_export_airbyte_ingestion_tables.py
        # Workspace root ~ /opt/airflow
        workspace_root = Path(__file__).resolve().parent.parent
        airbyte_env = workspace_root / "airbyte.env"
        power_service_env = workspace_root / "power_service.env"
        
        # Load env từ file cấu hình (force override)
        _load_env_file(str(airbyte_env))
        _load_env_file(str(power_service_env))
        
        # Verify credentials đã được load
        user = os.environ.get("AIRBYTE_BASIC_USER")
        password = os.environ.get("AIRBYTE_BASIC_PASSWORD")
        if not user or not password:
            raise RuntimeError(
                f"AIRBYTE_BASIC_USER hoặc AIRBYTE_BASIC_PASSWORD chưa được set. "
                f"User: {user is not None}, Password: {password is not None}"
            )
        logging.info(f"Using Airbyte Basic Auth user: {user}")

        connections = _list_connections_raw()
        sources_map = _list_sources_map()
        ingestion_rows = build_ingestion_rows(connections, sources_map)
        upsert_ingestion_tables_to_postgres(ingestion_rows)

    run = PythonOperator(
        task_id="export_airbyte_ingestion_tables",
        python_callable=_run_export_airbyte_ingestion_tables,
        on_success_callback=audit_on_task_success,
        on_failure_callback=audit_on_task_failure,
    )

    return run


dag = export_airbyte_ingestion_tables_dag()

