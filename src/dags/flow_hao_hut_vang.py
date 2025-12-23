from pendulum import datetime
from airflow.decorators import dag
from airflow.operators.bash_operator import BashOperator
from pendulum import datetime
from airflow.decorators import dag
from airflow.providers.airbyte.operators.airbyte import AirbyteTriggerSyncOperator
from airflow.operators.trigger_dagrun import TriggerDagRunOperator
from airflow.operators.bash_operator import BashOperator
from airflow.providers.common.sql.operators.sql import SQLExecuteQueryOperator

from airflow.operators.python import PythonOperator
from airflow.exceptions import AirflowFailException
from datetime import datetime
import requests
import time


@dag(
    dag_id="flow_hao_hut_vang",
    start_date=datetime(2025, 10, 13),
    schedule_interval="25 0-14 * * *",
    tags=["airbyte", "dbt"],
    catchup=False,
)

def extract_and_transform():
    """
    Runs the connection on Airbyte and then triggers the dbt DAG.
    """

    task1 = BashOperator(
    task_id='dbt_task',
    bash_command="""
        echo " Dọn các file .ipynb_checkpoints..."
        rm -rf /opt/airflow/dbt_project/models/**/.ipynb_checkpoints
        
        echo " Chạy dbt..."
        dbt run \
            --profiles-dir /opt/airflow/dbt_project/profiles \
            --project-dir /opt/airflow/dbt_project \
            --debug \
            --select \
                haohut_stg_eviction_gold \
                haohut_stg_journal_header \
                haohut_stg_journal_history \
                haohut_dim_journal\
                haohut_fact_gold_journal_current \
                haohut_fact_gold_movement \
                haohut_fact_gold_refining \
                haohut_fact_gold_summary
    """,
    )

    task1

extract_and_transform_dag = extract_and_transform()