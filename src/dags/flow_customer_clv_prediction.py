"""
DAG: Monthly Customer CLV Prediction
- Chạy vào 04:00 sáng ngày 1 tháng đầu tiên mỗi quý
- Gọi script Python:
    src/jobs/clv_customer_analysis.py
- Script sẽ:
    - Build snapshot
    - Append kết quả vào Postgres (customer_clv_prediction)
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
from jobs.clv_customer_analysis import main as run_clv_job


@dag(
    dag_id="flow_customer_clv_prediction",
    start_date=datetime(2026, 1, 1),
    #schedule="@daily",
    schedule="0 4 1 1,4,7,10 *",          # 04:00 sáng ngày 01/01, 01/04, 01/07, 01/10
    tags=["airbyte", "dbt"],
    catchup=False,
)

def extract_and_transform():
    """
    Runs the connection "Faker to BigQuery" on Airbyte and then triggers the dbt DAG.
    """
    # Airbyte sync task
    trigger_conn_1 = AirbyteTriggerSyncOperator(
        task_id="trigger_tblInvoice",
        airbyte_conn_id="airbyte_connection",
        connection_id="0d30535d-6d7d-461d-9016-ac4f39da58fa", # tblInvoice
        asynchronous=False,
        timeout=3600,
        wait_seconds=3
    )

    trigger_conn_2 = AirbyteTriggerSyncOperator(
        task_id="trigger_tblFCustomerOrder",
        airbyte_conn_id="airbyte_connection",
        connection_id="7f4f6cb8-b98e-4333-a73d-16b1ae768255", # tblFollowCustomerOrder
        asynchronous=False,
        timeout=3600,
        wait_seconds=3
    )

    trigger_conn_3 = AirbyteTriggerSyncOperator(
        task_id="trigger_OrderDetail",
        airbyte_conn_id="airbyte_connection",
        connection_id="9bca2a45-970b-41dd-8556-b86597aa07a5", # OrderHeader + OrderDetail
        asynchronous=False,
        timeout=3600,
        wait_seconds=3
    )

    trigger_conn_4 = AirbyteTriggerSyncOperator(
        task_id="trigger_tblCustomer",
        airbyte_conn_id="airbyte_connection",
        connection_id="82f284e4-e3a8-4840-a28e-69c75c30072f", # tblCustomer
        asynchronous=False,
        timeout=3600,
        wait_seconds=3
    )


    # wait_for_success_task = PythonOperator(
    #     task_id="wait_for_airbyte_last_sync_success",
    #     python_callable=wait_until_last_sync_success
    # )
    # sleep 60 && 



    run_clv_python = PythonOperator(
        task_id="run_clv_python",
        python_callable=run_clv_job,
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
                --select stg_customer_clv_prediction customer_clv_prediction
    """,
    )

    trigger_conn_1 >> trigger_conn_2 >> trigger_conn_3 >> trigger_conn_4 >> run_clv_python >> task1
    # run_clv_python >> task1

extract_and_transform_dag = extract_and_transform()