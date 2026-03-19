from pendulum import datetime
from airflow.decorators import dag
from airflow.operators.bash import BashOperator
from airflow.providers.airbyte.operators.airbyte import AirbyteTriggerSyncOperator
from airflow.operators.python import PythonOperator, ShortCircuitOperator

import importlib

from airbyte_common import DEFAULT_AIRBYTE_CONN_ID, get_airbyte_connection
from config.dashboard_config_store import load_dashboard_config
from dbt_common import build_dbt_run_bash_command
from jobs.audit_logger import (
    audit_on_task_success,
    audit_on_task_failure,
)
from jobs.airbyte_sync_policy import should_run_airbyte_sync
from powerbi_common import (
    refresh_powerbi_dataset as common_refresh_powerbi_dataset,
    on_dag_success,
    on_dag_failure,
)


# Code định danh dashboard trong config & dbt tags/meta
DASHBOARD_CODE = "dash_leadtime"

# Đọc config runtime (dag_id, schedule...) từ bảng dashboard_config
dashboard_cfg = load_dashboard_config(DASHBOARD_CODE)

# Load dbt models & Airbyte connection keys từ file config tương ứng: src/config/<code>_config.py
dash_cfg = importlib.import_module(f"config.{DASHBOARD_CODE}_config")
_code_upper = DASHBOARD_CODE.upper()
dbt_models = getattr(
    dash_cfg,
    "DBT_MODELS",
    getattr(dash_cfg, f"DBT_MODELS_{_code_upper}", []),
)
airbyte_keys = getattr(
    dash_cfg,
    "AIRBYTE_CONNECTION_KEYS",
    getattr(dash_cfg, f"AIRBYTE_CONNECTION_KEYS_{_code_upper}", []),
)


def refresh_powerbi_dataset(**context):
    """
    Wrapper dùng hàm dùng chung để refresh dataset Power BI cho dashboard này.
    Workspace/dataset được lấy từ bảng cấu hình (dashboard_config) trong Postgres.
    """
    return common_refresh_powerbi_dataset(
        dashboard_cfg.powerbi_workspace_id,
        dashboard_cfg.powerbi_dataset_id,
        **context,
    )


@dag(
    dag_id=dashboard_cfg.dag_id,
    start_date=datetime(2026, 3, 12),
    schedule_interval=dashboard_cfg.schedule_interval,
    catchup=False,
    max_active_runs=1,
    tags=["airbyte", "dbt", "powerbi"] if dashboard_cfg.powerbi_workspace_id else ["airbyte", "dbt"],
    # Chỉ dùng DAG-level callbacks để tránh gửi nhiều notification:
    # - on_dag_success: gửi 1 notification khi DAG thành công
    # - on_dag_failure: gửi 1 notification khi DAG run kết thúc ở trạng thái failed
    on_success_callback=on_dag_success,
    on_failure_callback=on_dag_failure,
)
def extract_and_transform():
    """
    Template DAG cho dashboard pipeline.

    Mục tiêu:
        - Đồng bộ dữ liệu từ Airbyte (nhiều source) với policy check
        - Chạy dbt transform cho toàn bộ models liên quan (dựa trên tag/meta + upstream trong manifest)
        - Refresh Power BI dataset (nếu có cấu hình)
        - Gửi notification Telegram khi thành công/thất bại
        - Luồng thực thi: 
          Start → Policy checks (song song) → Extract tasks (batch 3 tasks song song, tuần tự theo batch) 
          → dbt → Refresh Power BI → End
        - Các task cuối (dbt, refresh_powerbi, end) sẽ chạy ngay cả khi có upstream task bị skip
          (chỉ skip nếu có upstream task fail)
    """

    # ---------------------------
    # 1. Start
    # ---------------------------
    start = BashOperator(
        task_id="start",
        bash_command='echo "==== START DASHBOARD PIPELINE ===="',
        on_success_callback=audit_on_task_success,
        on_failure_callback=audit_on_task_failure,
    )

    # ---------------------------
    # 2. Extract: chạy song song các Airbyte sync task (với policy check)
    # Nhóm thành các batch 3 tasks để tránh quá tải server
    # ---------------------------
    airbyte_conn_id = DEFAULT_AIRBYTE_CONN_ID
    airbyte_tasks = []
    policy_check_tasks = []
    policy_extract_pairs = []
    WINDOW_SIZE = 5  # Số lượng Airbyte sync tasks chạy song song mỗi lần

    for key in sorted(airbyte_keys):
        conn = get_airbyte_connection(key)
        task_id = f"extract_{key}"

        # Tạo policy check task (ShortCircuitOperator) cho mỗi connection
        # Policy sẽ được đọc từ bảng airbyte_sync_policy trong DB
        # Sử dụng lambda với default argument để capture đúng giá trị trong closure
        def _make_policy_check_func(conn_key=key, conn_id=conn.id, conn_name=conn.ui_name):
            def _should_run(**context):
                dag_id = context["dag"].dag_id
                task_id_check = f"extract_{conn_key}"
                # Dùng min_success_interval_minutes mặc định = 0 (không giới hạn)
                # Nếu có policy trong DB sẽ override giá trị này
                return should_run_airbyte_sync(
                    dag_id=dag_id,
                    task_id=task_id_check,
                    connection_id=conn_id,
                    connection_name=conn_name,
                    min_success_interval_minutes=0,
                    airbyte_conn_id=airbyte_conn_id,
                )

            return _should_run

        check_policy = ShortCircuitOperator(
            task_id=f"check_{task_id}_policy",
            python_callable=_make_policy_check_func(),
            ignore_downstream_trigger_rules = False,
            on_success_callback=audit_on_task_success,
            on_failure_callback=audit_on_task_failure,
        )

        extract_task = AirbyteTriggerSyncOperator(
            task_id=task_id,
            trigger_rule="none_failed",
            airbyte_conn_id=airbyte_conn_id,
            connection_id=conn.id,
            asynchronous=False,
            timeout=3600,
            wait_seconds=3,
            on_success_callback=audit_on_task_success,
            on_failure_callback=audit_on_task_failure,
        )

        policy_check_tasks.append(check_policy)
        airbyte_tasks.append(extract_task)
        policy_extract_pairs.append((check_policy, extract_task))
        # Policy check phải chạy trước extract task
        check_policy >> extract_task

    # Nhóm thành các batch theo cặp (check_policy, extract_task)
    pair_batches = []
    for i in range(0, len(policy_extract_pairs), WINDOW_SIZE):
        pair_batches.append(policy_extract_pairs[i:i + WINDOW_SIZE])

    # ---------------------------
    # 3. Transform (dbt)
    # ---------------------------
    dbt_run = BashOperator(
        task_id="dbt_run",
        bash_command=build_dbt_run_bash_command(dbt_models),
        # trigger_rule="none_failed": chạy nếu không có upstream task nào fail
        # (cho phép skip, nhưng không cho phép fail)
        trigger_rule="none_failed",
        pool="dbt_pool",
        on_success_callback=audit_on_task_success,
        on_failure_callback=audit_on_task_failure,
    )

    # ---------------------------
    # 4. Power BI Refresh (nếu có cấu hình)
    # ---------------------------
    if dashboard_cfg.powerbi_workspace_id and dashboard_cfg.powerbi_dataset_id:
        refresh_powerbi = PythonOperator(
            task_id="refresh_powerbi_dataset",
            python_callable=refresh_powerbi_dataset,
            # trigger_rule="none_failed": chạy nếu không có upstream task nào fail
            trigger_rule="none_failed",
            on_success_callback=audit_on_task_success,
            on_failure_callback=audit_on_task_failure,
        )
    else:
        refresh_powerbi = None

    # ---------------------------
    # 5. End
    # ---------------------------
    end = BashOperator(
        task_id="end",
        bash_command='echo "==== END DASHBOARD PIPELINE ===="',
        # trigger_rule="none_failed": chạy nếu không có upstream task nào fail
        trigger_rule="none_failed",
        on_success_callback=audit_on_task_success,
        on_failure_callback=audit_on_task_failure,
    )

    # ---------------------------
    # 6. Define dependencies
    # ---------------------------
    if airbyte_tasks:
        # Start -> batch_1(check/extract song song) -> batch_1_done
        # -> batch_2(check/extract song song) -> ... -> dbt -> Power BI -> End
        previous_gate = start

        for batch_idx, batch_pairs in enumerate(pair_batches, start=1):
            batch_checks = [cp for cp, _ in batch_pairs]
            batch_extracts = [et for _, et in batch_pairs]

            previous_gate >> batch_checks

            batch_done = BashOperator(
                task_id=f"batch_{batch_idx}_done",
                bash_command=f'echo "==== BATCH {batch_idx} DONE ===="',
                trigger_rule="none_failed",
                on_success_callback=audit_on_task_success,
                on_failure_callback=audit_on_task_failure,
            )
            batch_extracts >> batch_done
            previous_gate = batch_done

        if refresh_powerbi:
            previous_gate >> dbt_run >> refresh_powerbi >> end
        else:
            previous_gate >> dbt_run >> end
    else:
        # Trường hợp chưa khai báo meta.airbyte_connection_key trong sources
        if refresh_powerbi:
            start >> dbt_run >> refresh_powerbi >> end
        else:
            start >> dbt_run >> end


extract_and_transform_dag = extract_and_transform()

