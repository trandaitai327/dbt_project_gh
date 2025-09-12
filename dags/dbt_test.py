from pendulum import datetime
from airflow.decorators import dag
from airflow.operators.bash_operator import BashOperator
from pendulum import datetime
from airflow.decorators import dag
from airflow.providers.airbyte.operators.airbyte import AirbyteTriggerSyncOperator
from airflow.operators.trigger_dagrun import TriggerDagRunOperator
from airflow.operators.bash_operator import BashOperator
from airflow.providers.postgres.operators.postgres import PostgresOperator

from airflow.operators.python import PythonOperator
from airflow.exceptions import AirflowFailException
from datetime import datetime
import requests
import time


API_URL = "http://172.17.90.120:8000/api/public/v1/jobs?connectionId=81c7af76-b965-4f55-8313-faf6601a919f&orderBy=updatedAt%7CDESC"

@dag(
    dag_id="test_flow_dbt_airbyte",
    start_date=datetime(2025, 9, 11),
    #schedule="@daily",
    schedule_interval="*/5 23-23,0-14 * * *",
    tags=["airbyte", "dbt"],
    catchup=False,
)


# @dag(
#     dag_id="dbt_run_dag",
#     start_date=datetime(2025, 8, 1),
#     schedule_interval="*/5 23-23,0-14 * * *",  # bạn có thể chỉnh lại theo nhu cầu
#     tags=["dbt"],
#     catchup=False,
# )
# def run_dbt():
#     """
#     DAG để chạy dbt run trong virtualenv
#     """
#     dbt_task = BashOperator(
#         task_id="dbt_run_task",
#         bash_command="""
#         dbt run --profiles-dir /opt/airflow/example_dbt_project/profiles --project-dir /opt/airflow/example_dbt_project --debug
#         """,
#     )

#     dbt_task

# dbt_run_dag = run_dbt()
def extract_and_transform():
    """
    Runs the connection "Faker to BigQuery" on Airbyte and then triggers the dbt DAG.
    """
    # Airbyte sync task
    extract_data = AirbyteTriggerSyncOperator(
        task_id="trigger_airbyte",
        airbyte_conn_id="airbyte_connection",
        connection_id="81c7af76-b965-4f55-8313-faf6601a919f", # Update with your Airbyte connection ID
        asynchronous=False,
        timeout=3600,
        wait_seconds=3
    )

    # wait_for_success_task = PythonOperator(
    #     task_id="wait_for_airbyte_last_sync_success",
    #     python_callable=wait_until_last_sync_success
    # )
    # sleep 60 && 
    task1 = BashOperator(
    task_id='dbt_task',
    bash_command='dbt run --profiles-dir /opt/airflow/example_dbt_project/profiles --project-dir /opt/airflow/example_dbt_project --debug',
    )


    extract_data >> task1

extract_and_transform_dag = extract_and_transform()