from __future__ import annotations

import os
from pathlib import Path

from pendulum import datetime
from airflow.decorators import dag
from airflow.operators.python import PythonOperator

from jobs.export_powerbi_datasets import (
    list_powerbi_datasets,
    upsert_datasets_to_postgres,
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
    dag_id="flow_export_powerbi_datasets",
    start_date=datetime(2026, 1, 1),
    schedule_interval=None,  # chỉ chạy khi trigger thủ công
    catchup=False,
    tags=["maintenance", "metadata", "powerbi"],
)
def export_powerbi_datasets_dag():
    """
    DAG maintenance: Export danh sách Power BI datasets
    vào bảng Postgres `dbo.powerbi_datasets` (overwrite mode).

    Bọc lại logic trong `jobs.export_powerbi_datasets`:
      - Gọi Power BI API để lấy datasets theo workspace.
      - Ghi (TRUNCATE + INSERT) vào bảng `dbo.powerbi_datasets`.
    """

    def _run_export_powerbi_datasets(**context):
        import logging
        
        # Xác định đường dẫn workspace root (từ vị trí file DAG).
        # Trong container Airflow: __file__ ~ /opt/airflow/dags/flow_export_powerbi_datasets.py
        # Workspace root ~ /opt/airflow
        workspace_root = Path(__file__).resolve().parent.parent
        power_service_env = workspace_root / "power_service.env"
        airbyte_env = workspace_root / "airbyte.env"
        
        # Load env từ file cấu hình (force override)
        _load_env_file(str(power_service_env))
        _load_env_file(str(airbyte_env))
        
        # Verify credentials đã được load
        tenant_id = os.environ.get("POWER_BI_TENANT_ID")
        client_id = os.environ.get("POWER_BI_CLIENT_ID")
        client_secret = os.environ.get("POWER_BI_CLIENT_SECRET")
        if not tenant_id or not client_id or not client_secret:
            raise RuntimeError(
                f"Power BI credentials chưa được set. "
                f"Tenant: {tenant_id is not None}, Client: {client_id is not None}, Secret: {client_secret is not None}"
            )
        logging.info(f"Using Power BI credentials (tenant: {tenant_id[:8]}...)")

        datasets = list_powerbi_datasets()
        upsert_datasets_to_postgres(datasets)

    run = PythonOperator(
        task_id="export_powerbi_datasets",
        python_callable=_run_export_powerbi_datasets,
        on_success_callback=audit_on_task_success,
        on_failure_callback=audit_on_task_failure,
    )

    return run


dag = export_powerbi_datasets_dag()

