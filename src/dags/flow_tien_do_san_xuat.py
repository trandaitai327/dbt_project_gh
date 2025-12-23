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
    dag_id="flow_tien_do_san_xuat",
    start_date=datetime(2025, 12, 8),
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
                stg_bagheader \
                khsx_stg_orderdetail \
                khsx_stg_orderheader \
                khsx_stg_baghistory \
                khsx_stg_tblpacking \
                khsx_stg_tblinvoice \
                khsx_stg_tblBagMissingComp \
                khsx_stg_mpdope \
                khsx_stg_bag_department \
                stg_productivity_factory \
                stg_hr_checkinout \
                khsx_stg_tblefficdetail \
                khsx_dim_mpdope \
                khsx_dim_order\
                khsx_dim_bag \
                khsx_fact_mpdope_itemno \
                khsx_fact_productivity_department \
                fact_productivity \
                khsx_fct_bag_summary 
    """,
    )

    task1

extract_and_transform_dag = extract_and_transform()