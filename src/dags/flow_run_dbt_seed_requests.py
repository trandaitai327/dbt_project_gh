from airflow import DAG
from airflow.operators.bash import BashOperator
from datetime import datetime, timedelta
import pendulum

local_tz = pendulum.timezone("Asia/Ho_Chi_Minh")

default_args = {
    "owner": "devops",
    "retries": 1,
    "retry_delay": timedelta(minutes=5)
}

with DAG(
    dag_id="flow_dbt_seed_requests",
    default_args=default_args,
    schedule_interval="00 17 * * *",   # 17:00 giờ VN
    start_date=datetime(2025, 12, 8, tzinfo=local_tz),
    catchup=False,
    tags=["dbt", "seed"]
) as dag:

    run_dbt_seed = BashOperator(
        task_id="run_dbt_seed_requests",
        # bash_command="cd /home/devops/e2e-data-platform/dbt_project && dbt seed --select requests_phan_hoi"
        bash_command="dbt seed \
                    --profiles-dir /opt/airflow/dbt_project/profiles \
                    --project-dir /opt/airflow/dbt_project \
                    --debug \
                    --select requests_phan_hoi_v2 \
                    hang_khach_tra_ve_nam_2026"
    )

    run_dbt_seed
