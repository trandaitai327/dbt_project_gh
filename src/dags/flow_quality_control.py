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
#     dag_id="flow_quality_control",
#     start_date=datetime(2025, 10, 13),
#     #schedule="@daily",
#     schedule_interval="*/55 23-23,0-14 * * *",
#     tags=["airbyte", "dbt"],
#     catchup=False,
# )

# def extract_and_transform():
  
#     start = BashOperator(task_id='start', bash_command='echo "Start"')
    
#     # Airbyte sync task
#     extract_Bagheader_BagHistory = AirbyteTriggerSyncOperator(
#         task_id="trigger_airbyte_bag",
#         airbyte_conn_id="airbyte_connection",
#         connection_id="5e2a74ee-79fb-4358-8ab5-8524f77a5bf1", # Update with your Airbyte connection ID
#         asynchronous=False,
#         timeout=3600,
#         wait_seconds=3
#     )

#     extract_Bagheader2025 = AirbyteTriggerSyncOperator(
#         task_id="trigger_airbyte_bagheader2025",
#         airbyte_conn_id="airbyte_connection",
#         connection_id="1f3336e5-4aaa-41a2-8546-b2e64abcc00b", # Update with your Airbyte connection ID
#         asynchronous=False,
#         timeout=3600,
#         wait_seconds=3
#     )

#     extract_Baghistory2025 = AirbyteTriggerSyncOperator(
#         task_id="trigger_airbyte_baghistory2025",
#         airbyte_conn_id="airbyte_connection",
#         connection_id="1436f42c-5b22-4c2c-ab0f-cebf6f2a0e33", # Update with your Airbyte connection ID
#         asynchronous=False,
#         timeout=3600,
#         wait_seconds=3
#     )

#     extract_Order = AirbyteTriggerSyncOperator(
#         task_id="trigger_airbyte_orders",
#         airbyte_conn_id="airbyte_connection",
#         connection_id="9bca2a45-970b-41dd-8556-b86597aa07a5", # Update with your Airbyte connection ID
#         asynchronous=False,
#         timeout=3600,
#         wait_seconds=3
#     )

#     extract_Mistake = AirbyteTriggerSyncOperator(
#         task_id="trigger_airbyte_mistake",
#         airbyte_conn_id="airbyte_connection",
#         connection_id="4583c1b7-d0ac-4dd5-89e8-7a5bcdc71a2a", # Update with your Airbyte connection ID
#         asynchronous=False,
#         timeout=3600,
#         wait_seconds=3
#     )

#     # wait_for_success_task = PythonOperator(
#     #     task_id="wait_for_airbyte_last_sync_success",
#     #     python_callable=wait_until_last_sync_success
#     # )
#     # sleep 60 && 
#     dbt = BashOperator(
#     task_id='dbt_task',
#     bash_command="""
#         echo " Dọn các file .ipynb_checkpoints..."
#         rm -rf /opt/airflow/dbt_project/models/**/.ipynb_checkpoints
        
#         echo " Chạy dbt..."
#         dbt run --profiles-dir /opt/airflow/dbt_project/profiles \
#                 --project-dir /opt/airflow/dbt_project \
#                 --debug \
#                 --target prod \
#                 --select stg_bagheader  stg_mistakehistory stg_mistake stg_employee_mistake stg_baghistory  dim_bag dim_employee_mistake dim_mistake dim_workcenter fact_baghistory fact_mistakehistory 
#     """,
#     )

#     end = BashOperator(task_id='end', bash_command='echo "End"')

#     start >> [extract_Bagheader_BagHistory,extract_Bagheader2025,extract_Baghistory2025,extract_Order,extract_Mistake] >> dbt >> end

# extract_and_transform_dag = extract_and_transform()

from pendulum import datetime
from airflow.decorators import dag
from airflow.operators.bash import BashOperator
from airflow.providers.airbyte.operators.airbyte import AirbyteTriggerSyncOperator
from airflow.operators.python import PythonOperator

from powerbi_common import (
    refresh_powerbi_dataset as common_refresh_powerbi_dataset,
    on_dag_success,
    on_dag_failure,
)

# Power BI Configuration for Quality Control Dashboard
# Workspace ID: 974c50a4-a661-4488-a928-50d8c26cfe4e
# Dataset ID: 47eaf310-d865-4916-81eb-cefcbd6aedf9
# Link: https://app.powerbi.com/onelake/details/974c50a4-a661-4488-a928-50d8c26cfe4e/dataset/47eaf310-d865-4916-81eb-cefcbd6aedf9/overview
POWER_BI_WORKSPACE_ID = "974c50a4-a661-4488-a928-50d8c26cfe4e"
POWER_BI_DATASET_ID = "47eaf310-d865-4916-81eb-cefcbd6aedf9"


def refresh_powerbi_dataset(**context):
    """
    Wrapper dùng hàm dùng chung để refresh dataset Power BI cho dashboard Quality Control.
    Có thể tái sử dụng ở các DAG khác bằng cách truyền workspace_id / dataset_id tương ứng.
    """
    return common_refresh_powerbi_dataset(
        POWER_BI_WORKSPACE_ID,
        POWER_BI_DATASET_ID,
        **context,
    )


@dag(
    dag_id="flow_quality_control",
    start_date=datetime(2025, 10, 13),
    schedule_interval="0 */12 * * *",  
    catchup=False,
    tags=["airbyte", "dbt", "powerbi"],
    # Chỉ dùng DAG-level callbacks để tránh gửi nhiều notification:
    # - on_dag_success: gửi 1 notification khi DAG thành công
    # - on_dag_failure: gửi 1 notification khi DAG run kết thúc ở trạng thái failed
    on_success_callback=on_dag_success,
    on_failure_callback=on_dag_failure,
)
def extract_and_transform():
    """
    DAG: flow_quality_control
    Mục tiêu:
        - Đồng bộ dữ liệu từ Airbyte (nhiều source)
        - Chạy dbt transform
        - Refresh Power BI dataset cho Quality Control dashboard
        - Gửi notification Telegram khi thành công/thất bại
        - Luồng thực thi: Start → Extract song song → dbt → Refresh Power BI → End
    """

    # ---------------------------
    # 1 Start
    # ---------------------------
    start = BashOperator(
        task_id="start",
        bash_command='echo "==== START FLOW QUALITY CONTROL ===="',
    )

    # ---------------------------
    # 2 Extract: chạy song song 5 Airbyte sync task
    # ---------------------------
    airbyte_conn_id = "airbyte_connection"

    extract_bag = AirbyteTriggerSyncOperator(
        task_id="extract_bag",
        airbyte_conn_id=airbyte_conn_id,
        connection_id="5e2a74ee-79fb-4358-8ab5-8524f77a5bf1",
        asynchronous=False,
        timeout=3600,
        wait_seconds=3,
    )

    extract_bagheader2025 = AirbyteTriggerSyncOperator(
        task_id="extract_bagheader2026",
        airbyte_conn_id=airbyte_conn_id,
        connection_id="1f3336e5-4aaa-41a2-8546-b2e64abcc00b",
        asynchronous=False,
        timeout=3600,
        wait_seconds=3,
    )

    extract_baghistory2025 = AirbyteTriggerSyncOperator(
        task_id="extract_baghistory2026",
        airbyte_conn_id=airbyte_conn_id,
        connection_id="1436f42c-5b22-4c2c-ab0f-cebf6f2a0e33",
        asynchronous=False,
        timeout=3600,
        wait_seconds=3,
    )

    extract_order = AirbyteTriggerSyncOperator(
        task_id="extract_order",
        airbyte_conn_id=airbyte_conn_id,
        connection_id="9bca2a45-970b-41dd-8556-b86597aa07a5",
        asynchronous=False,
        timeout=3600,
        wait_seconds=3,
    )

    extract_mistake = AirbyteTriggerSyncOperator(
        task_id="extract_mistake",
        airbyte_conn_id=airbyte_conn_id,
        connection_id="4583c1b7-d0ac-4dd5-89e8-7a5bcdc71a2a",
        asynchronous=False,
        timeout=3600,
        wait_seconds=3,
    )

    extract_effic = AirbyteTriggerSyncOperator(
        task_id="extract_effic",
        airbyte_conn_id=airbyte_conn_id,
        connection_id="016df6b2-bfe4-4717-b518-b9d73480edbd",
        asynchronous=False,
        timeout=3600,
        wait_seconds=3,
    )


    # ---------------------------
    # 3 Transform (dbt)
    # ---------------------------
    dbt_run = BashOperator(
        task_id="dbt_run",
        bash_command="""
            echo " Dọn các file .ipynb_checkpoints..."
            rm -rf /opt/airflow/dbt_project/models/**/.ipynb_checkpoints

            echo " Chạy dbt models..."
            dbt run --profiles-dir /opt/airflow/dbt_project/profiles \
                    --project-dir /opt/airflow/dbt_project \
                    --debug \
                    --target prod \
                    --select stg_bagheader stg_mistakehistory stg_mistake stg_tbldailyout stg_tbldailyin\
                             stg_employee_mistake stg_baghistory \
                             dim_bag dim_employee_mistake dim_mistake \
                             dim_workcenter fact_bag_process fact_mistakehistory \
                             +fact_efficdetail +fct_daily_output_of_factory \
                             agg_bag_qty_daily
        """,
    )

    # ---------------------------
    # 4 Power BI Refresh
    # ---------------------------
    refresh_powerbi = PythonOperator(
        task_id="refresh_powerbi_dataset",
        python_callable=refresh_powerbi_dataset,
    )

    # ---------------------------
    # 5 End
    # ---------------------------
    end = BashOperator(
        task_id="end",
        bash_command='echo "==== END FLOW QUALITY CONTROL ===="',
    )

    # ---------------------------
    # 6 Define dependencies (song song)
    # ---------------------------
    start >> [
        extract_bag,
        extract_bagheader2025,
        extract_baghistory2025,
        extract_order,
        extract_mistake,
        extract_effic,
    ] >> dbt_run >> refresh_powerbi >> end

    # start >> dbt_run >> refresh_powerbi >> end
# Instantiate DAG
extract_and_transform_dag = extract_and_transform()
