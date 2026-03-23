from pendulum import datetime
from datetime import timedelta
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

# Power BI Configuration for Kinh Doanh (Sales/Business) Dashboard
# Workspace: 083a0f86-1e45-41cf-80ae-b194e115907c
# Dataset:   21e5172d-db25-455e-9a4f-012c06065447
POWER_BI_WORKSPACE_ID = "083a0f86-1e45-41cf-80ae-b194e115907c"
POWER_BI_DATASET_ID = "21e5172d-db25-455e-9a4f-012c06065447"

# ---------------------------------------------------------------------------
# Airbyte connections cần sync raw data (bronze layer)
# Mapping từ staging → source tables → airbyte_connection_key
# ---------------------------------------------------------------------------
AIRBYTE_SYNC_KEYS = [
    # stg_bagheader, khsx_stg_baghistory  ← BagHeader, BagHistory
    #"mssql__bag",
    # stg_bagheader, khsx_stg_baghistory  ← Bagheader2026, Baghistory2026
    #"mssql__bag_header__2026",
    #"mssql__bag_history__2026",
    "cdc__mssql__bag__2026",
    "cdc__mssql__bag_header",
    "cdc__mssql__bag_history",
    # Dữ liệu lịch sử 2024/2025 - đã sync 1 lần, không cần sync định kỳ:
    # "mssql__bag__2025",
    # "mssql__bag__2024",
    # stg_bagheader, khsx_stg_orderheader, khsx_stg_orderdetail ← OrderHeader, OrderDetail
    "cdc__mssql__order",
    # khsx_stg_tblpacking ← tblPacking
    "cdc__mssql__packing",
    # khsx_stg_tblpacking ← tblPacking2026
    "cdc__mssql__packing__2026",
    # khsx_stg_tblinvoice ← tblInvoice
    "cdc__mssql__invoice",
    # stg_tblefficdetail (→ khsx_stg_bag_department, khsx_stg_bag_department_wax) ← tblEfficDetail
    #"mssql__efficiency", 
    "cdc__mssql__effic",
    # khsx_stg_tblBagMissingComp ← tblBagMissingComp
    "cdc__mssql__bag_missing_comp",
    # khsx_stg_tblcustomer ← tblCustomer
    #"mssql__customer",
    # khsx_stg_tblcatalog ← tblCatalog
    #"cdc__mssql__catalog",
    # khsx_stg_tblitem ← tblItem
    #"cdc__mssql__item",
    # khsx_stg_wc_name_group_sort ← wc_name_group_sort (file)
    #"file__wc_name_group_sort",
    # khsx_stg_followcustomerorder ← tblFollowCustomerOrder
    "cdc__mssql__follow_customer_order",
]

# ---------------------------------------------------------------------------
# dbt marts models cho báo cáo Kinh Doanh
# Dùng + prefix để tự động include tất cả upstream staging & intermediate models
# ---------------------------------------------------------------------------
DBT_MODELS = [
    "+khsx_dim_bag",
    "+khsx_dim_sales_order",
    "+khsx_dim_order",
    "+khsx_dim_tblcatalog",
    "+khsx_dim_tblitem",
    "+khsx_dim_date",
    "+khsx_dim_customer",
    "+customer_clv_prediction",
    "+rfm_customer_segment",
]


def refresh_powerbi_dataset(**context):
    return common_refresh_powerbi_dataset(
        POWER_BI_WORKSPACE_ID,
        POWER_BI_DATASET_ID,
        **context,
    )


@dag(
    dag_id="flow_kinh_doanh",
    start_date=datetime(2026, 3, 9),
    schedule_interval="0 18,1,3,5,7,9,11 * * *",
    catchup=False,
    tags=["airbyte", "dbt", "powerbi", "kinh-doanh"],
    on_success_callback=on_dag_success,
    on_failure_callback=on_dag_failure,
)
def flow_kinh_doanh():
    """
    DAG: flow_kinh_doanh
    Báo cáo Kinh Doanh (Sales/Business).

    Luồng:
        Start
          → Extract song song (Airbyte sync raw data - bronze)
          → dbt run (staging + marts)
          → Refresh Power BI dataset
          → End

    dbt marts models:
        khsx_dim_bag, khsx_dim_sales_order, khsx_dim_order,
        khsx_dim_tblcatalog, khsx_dim_tblitem, khsx_dim_date,
        customer_clv_prediction, rfm_customer_segment
    """

    start = BashOperator(
        task_id="start",
        bash_command='echo "==== START FLOW KINH DOANH ===="',
    )

    # ------------------------------------------------------------------
    # Extract: sync song song các Airbyte connections (bronze layer)
    # ------------------------------------------------------------------
    extract_tasks = []
    for key in AIRBYTE_SYNC_KEYS:
        conn = AIRBYTE_CONNECTIONS[key]
        safe_task_id = f"extract_{key}".replace("__", "_")
        task = AirbyteTriggerSyncOperator(
            task_id=safe_task_id,
            airbyte_conn_id=DEFAULT_AIRBYTE_CONN_ID,
            connection_id=conn.id,
            asynchronous=False,
            timeout=3600,
            wait_seconds=3,
            retries=2,
            retry_delay=timedelta(minutes=3),
        )
        extract_tasks.append(task)

    # ------------------------------------------------------------------
    # Transform: dbt run staging + marts
    # ------------------------------------------------------------------
    dbt_run = BashOperator(
        task_id="dbt_run",
        bash_command=build_dbt_run_bash_command(DBT_MODELS),
    )

    # ------------------------------------------------------------------
    # Refresh Power BI dataset
    # ------------------------------------------------------------------
    refresh_powerbi = PythonOperator(
        task_id="refresh_powerbi_dataset",
        python_callable=refresh_powerbi_dataset,
        retries=2,
        retry_delay=timedelta(minutes=5),
    )

    end = BashOperator(
        task_id="end",
        bash_command='echo "==== END FLOW KINH DOANH ===="',
    )

    # ------------------------------------------------------------------
    # Dependencies: Start → Extract (parallel) → dbt → Power BI → End
    # ------------------------------------------------------------------
    start >> extract_tasks >> dbt_run >> refresh_powerbi >> end


flow_kinh_doanh_dag = flow_kinh_doanh()
