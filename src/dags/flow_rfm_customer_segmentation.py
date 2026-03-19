"""
DAG: Monthly RFM Customer Segmentation
- Chạy vào 02:00 sáng ngày 1 hàng tháng
- Gọi script Python:
    src/jobs/rfm_customer_segmentation.py
- Script sẽ:
    - Build snapshot RFM
    - Append kết quả vào Postgres (rfm_customer_segment)
"""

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
from jobs.rfm_customer_segmentation import main as run_rfm_job


@dag(
    dag_id="flow_rfm_customer_segmentation",
    start_date=datetime(2026, 1, 1),
    #schedule="@daily",
    schedule_interval="0 2 1 * *",          # 02:00 sáng ngày 1 hàng tháng
    tags=["airbyte", "dbt"],
    catchup=False,
)

def extract_and_transform():
    """
    Runs the connection "Faker to BigQuery" on Airbyte and then triggers the dbt DAG.
    """
    # Airbyte sync task
    trigger_conn_1 = AirbyteTriggerSyncOperator(
        task_id="trigger_airbyte1",
        airbyte_conn_id="airbyte_connection",
        connection_id="942adb28-439f-4047-9caf-0a96030b5583", # tblDailyIN -> Postgres DWH
        asynchronous=False,
        timeout=3600,
        wait_seconds=3
    )

    trigger_conn_2 = AirbyteTriggerSyncOperator(
        task_id="trigger_airbyte2",
        airbyte_conn_id="airbyte_connection",
        connection_id="c0ab8cac-4754-4113-93b2-aecb93bc6418", # tblDailyOUT → Postgres DWH
        asynchronous=False,
        timeout=3600,
        wait_seconds=3
    )

    trigger_conn_3 = AirbyteTriggerSyncOperator(
        task_id="trigger_airbyte3",
        airbyte_conn_id="airbyte_connection",
        connection_id="0d30535d-6d7d-461d-9016-ac4f39da58fa", # tblInvoice
        asynchronous=False,
        timeout=3600,
        wait_seconds=3
    )

    trigger_conn_4 = AirbyteTriggerSyncOperator(
        task_id="trigger_airbyte4",
        airbyte_conn_id="airbyte_connection",
        connection_id="7f4f6cb8-b98e-4333-a73d-16b1ae768255", # tblFollowCustomerOrder
        asynchronous=False,
        timeout=3600,
        wait_seconds=3
    )

    trigger_conn_5 = AirbyteTriggerSyncOperator(
        task_id="trigger_airbyte5",
        airbyte_conn_id="airbyte_connection",
        connection_id="9bca2a45-970b-41dd-8556-b86597aa07a5", # OrderHeader + OrderDetail
        asynchronous=False,
        timeout=3600,
        wait_seconds=3
    )

    trigger_conn_6 = AirbyteTriggerSyncOperator(
        task_id="trigger_airbyte6",
        airbyte_conn_id="airbyte_connection",
        connection_id="9ac20708-742b-4cae-bebd-1865c6b89cf9", # tblPacking
        asynchronous=False,
        timeout=3600,
        wait_seconds=3
    )

    trigger_conn_7 = AirbyteTriggerSyncOperator(
        task_id="trigger_airbyte7",
        airbyte_conn_id="airbyte_connection",
        connection_id="0d30535d-6d7d-461d-9016-ac4f39da58fa", # tblInvoice
        asynchronous=False,
        timeout=3600,
        wait_seconds=3
    )


    # wait_for_success_task = PythonOperator(
    #     task_id="wait_for_airbyte_last_sync_success",
    #     python_callable=wait_until_last_sync_success
    # )
    # sleep 60 && 



    run_rfm_python = PythonOperator(
        task_id="run_rfm_python",
        python_callable=run_rfm_job,
    )


    task1 = BashOperator(
    task_id='dbt_task',
    bash_command="""
        echo " Dọn các file .ipynb_checkpoints..."
        rm -rf /opt/airflow/dbt_project/models/**/.ipynb_checkpoints
        
        echo " Chạy dbt..."
        dbt build --profiles-dir /opt/airflow/dbt_project/profiles \
                --project-dir /opt/airflow/dbt_project \
                --debug \
                --target prod \
                --select stg_rfm_customer_segment rfm_customer_segment
    """,
    )

    trigger_conn_1 >> trigger_conn_2 >> trigger_conn_3 >> trigger_conn_4 >> trigger_conn_5 >> trigger_conn_6 >> trigger_conn_7 >> run_rfm_python >> task1
    # run_rfm_python >> task1

extract_and_transform_dag = extract_and_transform()
