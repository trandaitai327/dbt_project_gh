# from pendulum import datetime
# from airflow.decorators import dag
# from airflow.operators.bash_operator import BashOperator
# from pendulum import datetime
# from airflow.decorators import dag
# from airflow.providers.airbyte.operators.airbyte import AirbyteTriggerSyncOperator
# from airflow.operators.trigger_dagrun import TriggerDagRunOperator
# from airflow.operators.bash_operator import BashOperator
# from airflow.providers.common.sql.operators.sql import SQLExecuteQueryOperator

# from airflow.operators.python import PythonOperator
# from airflow.exceptions import AirflowFailException
# from datetime import datetime
# import requests
# import time


# API_URL = "http://172.17.90.120:8000/api/public/v1/jobs?connectionId=5d8746cf-9c13-4979-9d87-c3a44a72130d&orderBy=updatedAt%7CDESC"

# # @dag(
# #     dag_id="flow_productivity",
# #     start_date=datetime(2025, 9, 11),   # Airflow hiểu UTC
# #     schedule_interval=[
# #         "30-59/5 0 * * *",   # 07:30–07:59 VN
# #         "*/5 1 * * *",       # 08:00–08:59 VN
# #         "0 2 * * *",         # 09:00 VN

# #         "50-59/5 9 * * *",   # 16:50–16:59 VN
# #         "*/5 10 * * *",      # 17:00–17:59 VN
# #         "0 11 * * *",        # 18:00 VN

# #         "0 23 * * *",        # 06:00 VN
# #         "0 0-14 * * *",      # 07:00–21:00 VN, mỗi tiếng
# #     ],
# #     tags=["airbyte", "dbt"],
# #     catchup=False,
# # )
# @dag(
#     dag_id="flow_productivity",
#     start_date=datetime(2025, 12, 5),
#     #schedule="@daily",
#     schedule_interval="*/55 23-23,0-14 * * *",
#     tags=["airbyte", "dbt"],
#     catchup=False,
# )

# def extract_and_transform():
#     """
#     Runs the connection "Faker to BigQuery" on Airbyte and then triggers the dbt DAG.
#     """
#     # Airbyte sync task
#     extract_data = AirbyteTriggerSyncOperator(
#         task_id="trigger_airbyte",
#         airbyte_conn_id="airbyte_connection",
#         connection_id="5d8746cf-9c13-4979-9d87-c3a44a72130d", # Update with your Airbyte connection ID
#         asynchronous=False,
#         timeout=3600,
#         wait_seconds=3
#     )

#     # wait_for_success_task = PythonOperator(
#     #     task_id="wait_for_airbyte_last_sync_success",
#     #     python_callable=wait_until_last_sync_success
#     # )
#     # sleep 60 && 
#     task1 = BashOperator(
#     task_id='dbt_task',
#     bash_command="""
#         echo " Dọn các file .ipynb_checkpoints..."
#         rm -rf /opt/airflow/dbt_project/models/**/.ipynb_checkpoints
        
#         echo " Chạy dbt..."
#         dbt run --profiles-dir /opt/airflow/dbt_project/profiles \
#                 --project-dir /opt/airflow/dbt_project \
#                 --debug \
#                 --target prod \
#                 --select stg_department stg_employee  stg_hr_employee stg_hr_checkinout stg_productivity_factory \
#                 dim_date dim_departments dim_employee +fact_productivity fact_checkinout dim_hr_employee
#     """,
#     )

#     # task1
#     extract_data >> task1

# extract_and_transform_dag = extract_and_transform()


######################

from pendulum import datetime
from airflow.decorators import dag
from airflow.operators.bash_operator import BashOperator
from airflow.providers.airbyte.operators.airbyte import AirbyteTriggerSyncOperator
from airflow.operators.trigger_dagrun import TriggerDagRunOperator
from airflow.providers.common.sql.operators.sql import SQLExecuteQueryOperator
from airflow.operators.python import PythonOperator

from powerbi_common import (
    refresh_powerbi_dataset as common_refresh_powerbi_dataset,
    on_dag_success,
    on_dag_failure,
)

API_URL = "http://172.17.90.120:8000/api/public/v1/jobs?connectionId=5d8746cf-9c13-4979-9d87-c3a44a72130d&orderBy=updatedAt%7CDESC"

# Power BI Configuration
POWER_BI_WORKSPACE_ID = "974c50a4-a661-4488-a928-50d8c26cfe4e"
POWER_BI_DATASET_ID = "cd9238f9-deb2-4164-8ac8-10a1fac31d65"

def refresh_powerbi_dataset(**context):
    """
    Wrapper dùng hàm dùng chung để refresh dataset Power BI cho dashboard năng suất.
    Có thể tái sử dụng ở các DAG khác bằng cách truyền workspace_id / dataset_id tương ứng.
    """
    return common_refresh_powerbi_dataset(
        POWER_BI_WORKSPACE_ID,
        POWER_BI_DATASET_ID,
        **context,
    )


# @dag(
#     dag_id="flow_productivity",
#     start_date=datetime(2025, 9, 11),   # Airflow hiểu UTC
#     schedule_interval=[
#         "30-59/5 0 * * *",   # 07:30–07:59 VN
#         "*/5 1 * * *",       # 08:00–08:59 VN
#         "0 2 * * *",         # 09:00 VN

#         "50-59/5 9 * * *",   # 16:50–16:59 VN
#         "*/5 10 * * *",      # 17:00–17:59 VN
#         "0 11 * * *",        # 18:00 VN

#         "0 23 * * *",        # 06:00 VN
#         "0 0-14 * * *",      # 07:00–21:00 VN, mỗi tiếng
#     ],
#     tags=["airbyte", "dbt"],
#     catchup=False,
# )
@dag(
    dag_id="flow_productivity",
    start_date=datetime(2025, 12, 5),
    #schedule="@daily",
    schedule_interval="0 23-23,0-14 * * *",
    tags=["airbyte", "dbt"],
    catchup=False,
    # Chỉ dùng DAG-level callbacks để tránh gửi nhiều notification:
    # - on_dag_success: gửi 1 notification khi DAG thành công
    # - on_dag_failure: gửi 1 notification khi DAG run kết thúc ở trạng thái failed
    on_success_callback=on_dag_success,
    on_failure_callback=on_dag_failure,
)
def extract_and_transform():
    """
    Runs the connection "Faker to BigQuery" on Airbyte and then triggers the dbt DAG.
    """
    # Airbyte sync task
    extract_data = AirbyteTriggerSyncOperator(
        task_id="trigger_airbyte",
        airbyte_conn_id="airbyte_connection",
        connection_id="5d8746cf-9c13-4979-9d87-c3a44a72130d", # Update with your Airbyte connection ID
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
    bash_command="""
        echo " Dọn các file .ipynb_checkpoints..."
        rm -rf /opt/airflow/dbt_project/models/**/.ipynb_checkpoints
        
        echo " Chạy dbt..."
        dbt run --profiles-dir /opt/airflow/dbt_project/profiles \
                --project-dir /opt/airflow/dbt_project \
                --debug \
                --target prod \
                --select stg_department stg_employee  stg_hr_employee stg_hr_checkinout stg_productivity_factory \
                dim_date dim_departments dim_employee +fact_productivity fact_checkinout dim_hr_employee
    """,
    )

    # Power BI refresh task
    refresh_powerbi = PythonOperator(
        task_id="refresh_powerbi_dataset",
        python_callable=refresh_powerbi_dataset,
    )

    # Task flow: extract_data >> task1 >> refresh_powerbi
    extract_data >> task1 >> refresh_powerbi

extract_and_transform_dag = extract_and_transform()


# Test DAG - chỉ chạy task refresh_powerbi để thử nghiệm (đã comment, uncomment nếu cần test riêng)
# @dag(
#     dag_id="test_refresh_powerbi",
#     start_date=datetime(2025, 12, 5),
#     schedule=None,  # Manual trigger only
#     tags=["test", "powerbi"],
#     catchup=False,
# )
# def test_refresh_powerbi():
#     """
#     DAG test để chạy riêng task refresh Power BI dataset.
#     """
#     refresh_powerbi = PythonOperator(
#         task_id="refresh_powerbi_dataset",
#         python_callable=refresh_powerbi_dataset,
#     )
#     
#     refresh_powerbi
# 
# test_refresh_powerbi_dag = test_refresh_powerbi()

