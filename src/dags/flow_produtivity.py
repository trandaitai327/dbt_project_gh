"""
DAG pipeline Năng suất lao động (Productivity).

Luồng: Airbyte (full sync MSSQL productivity) → dbt run các model liên quan → refresh Power BI.
"""

from datetime import timedelta

from pendulum import datetime
from airflow.decorators import dag
from airflow.operators.bash import BashOperator
from airflow.providers.airbyte.operators.airbyte import AirbyteTriggerSyncOperator
from airflow.operators.python import PythonOperator

from airbyte_common import AIRBYTE_CONNECTIONS, DEFAULT_AIRBYTE_CONN_ID
from dbt_common import build_dbt_run_bash_command
from powerbi_common import (
    refresh_powerbi_dataset as common_refresh_powerbi_dataset,
    on_dag_success,
    on_dag_failure,
)

# Power BI — dashboard Năng suất (cùng workspace với một số báo cáo nội bộ)
POWER_BI_WORKSPACE_ID = "974c50a4-a661-4488-a928-50d8c26cfe4e"
POWER_BI_DATASET_ID = "cd9238f9-deb2-4164-8ac8-10a1fac31d65"

# ---------------------------------------------------------------------------
# Airbyte: bronze layer (key trùng airbyte_common.AIRBYTE_CONNECTIONS)
# ---------------------------------------------------------------------------
AIRBYTE_SYNC_KEYS = [
    "full__mssql__productivity",
]

# ---------------------------------------------------------------------------
# dbt selectors — staging + dims/facts cho báo cáo năng suất
# ---------------------------------------------------------------------------
DBT_MODELS = [
    "stg_department",
    "stg_employee",
    "stg_hr_employee",
    "stg_hr_checkinout",
    "stg_productivity_factory",
    "dim_date",
    "dim_departments",
    "dim_employee",
    "+fact_productivity",
    "fact_checkinout",
    "dim_hr_employee",
]


def refresh_powerbi_dataset(**context):
    return common_refresh_powerbi_dataset(
        POWER_BI_WORKSPACE_ID,
        POWER_BI_DATASET_ID,
        **context,
    )


@dag(
    dag_id="flow_productivity",
    start_date=datetime(2025, 12, 5),
    schedule_interval="0 23-23,0-14 * * *",
    catchup=False,
    tags=["airbyte", "dbt", "powerbi", "nang-suat"],
    on_success_callback=on_dag_success,
    on_failure_callback=on_dag_failure,
)
def flow_productivity():
    """
    DAG: flow_productivity

    Luồng:
        Start → sync Airbyte (full__mssql__productivity) → dbt run → refresh Power BI → End

    Thông báo Telegram: dùng callback cấp DAG (on_success / on_failure) từ powerbi_common.
    """
    start = BashOperator(
        task_id="start",
        bash_command='echo "==== START FLOW PRODUCTIVITY ===="',
    )

    extract_tasks = []
    for key in AIRBYTE_SYNC_KEYS:
        conn = AIRBYTE_CONNECTIONS[key]
        safe_task_id = f"extract_{key}".replace("__", "_")
        extract_tasks.append(
            AirbyteTriggerSyncOperator(
                task_id=safe_task_id,
                airbyte_conn_id=DEFAULT_AIRBYTE_CONN_ID,
                connection_id=conn.id,
                asynchronous=False,
                timeout=3600,
                wait_seconds=3,
                retries=2,
                retry_delay=timedelta(minutes=3),
            )
        )

    dbt_run = BashOperator(
        task_id="dbt_run",
        bash_command=build_dbt_run_bash_command(DBT_MODELS),
    )

    refresh_powerbi = PythonOperator(
        task_id="refresh_powerbi_dataset",
        python_callable=refresh_powerbi_dataset,
        retries=2,
        retry_delay=timedelta(minutes=5),
    )

    end = BashOperator(
        task_id="end",
        bash_command='echo "==== END FLOW PRODUCTIVITY ===="',
    )

    start >> extract_tasks >> dbt_run >> refresh_powerbi >> end


flow_productivity_dag = flow_productivity()
