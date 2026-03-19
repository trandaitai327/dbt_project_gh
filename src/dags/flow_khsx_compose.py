from pendulum import datetime
from airflow.decorators import dag
from airflow.operators.bash import BashOperator
from airflow.providers.airbyte.operators.airbyte import AirbyteTriggerSyncOperator
from airflow.operators.python import PythonOperator, ShortCircuitOperator

from airbyte_common import DEFAULT_AIRBYTE_CONN_ID, get_airbyte_connection
from config.dashboard_config_store import load_pipeline_config
from dbt_common import build_dbt_run_bash_command
from jobs.audit_logger import (
    audit_on_task_success,
    audit_on_task_failure,
)
from jobs.airbyte_sync_policy import should_run_airbyte_sync
from jobs.powerbi_refresh_policy import should_refresh_powerbi_dataset
from powerbi_common import (
    refresh_powerbi_dataset as common_refresh_powerbi_dataset,
    on_dag_success,
    on_dag_failure,
)


PIPELINE_CODE = "khsx_compose"

pipeline_cfg = load_pipeline_config(PIPELINE_CODE)


@dag(
    dag_id=pipeline_cfg.dag_id,
    start_date=datetime(2026, 3, 17),
    schedule_interval=pipeline_cfg.schedule_interval,
    catchup=False,
    max_active_runs=1,
    tags=["consolidated", "airbyte", "dbt", "powerbi"],
    on_success_callback=on_dag_success,
    on_failure_callback=on_dag_failure,
)
def consolidated_pipeline():
    """
    Consolidated pipeline: gom nhiều dashboard vào chung một DAG.

    Ưu điểm:
      - Airbyte connections chỉ sync 1 lần (dedup), giảm tải MSSQL source và Postgres.
      - dbt run 1 lần cho union models (tránh deadlock do 2 DAG cùng dbt_run).
      - Power BI refresh chọn lọc: mỗi dashboard chỉ refresh khi đủ interval riêng.

    Luồng thực thi:
      Start → Policy checks + Airbyte sync (batch BATCH_SIZE song song)
      → dbt run (pool="dbt_pool", chỉ 1 dbt_run tại 1 thời điểm trên toàn hệ thống)
      → [check_refresh_dash_A → refresh_powerbi_dash_A] (song song giữa các dashboard)
        [check_refresh_dash_B → refresh_powerbi_dash_B]
        ...
      → End
    """

    BATCH_SIZE = pipeline_cfg.batch_size or 5

    # ----- 1. Start -----
    start = BashOperator(
        task_id="start",
        bash_command='echo "==== START CONSOLIDATED PIPELINE ===="',
        on_success_callback=audit_on_task_success,
        on_failure_callback=audit_on_task_failure,
    )

    # ----- 2. Extract: Airbyte sync (union connections, batched) -----
    airbyte_conn_id = DEFAULT_AIRBYTE_CONN_ID
    policy_extract_pairs = []

    for key in sorted(pipeline_cfg.all_airbyte_keys):
        conn = get_airbyte_connection(key)
        task_id = f"extract_{key}"

        def _make_policy_check_func(conn_key=key, conn_id=conn.id, conn_name=conn.ui_name):
            def _should_run(**context):
                dag_id = context["dag"].dag_id
                task_id_check = f"extract_{conn_key}"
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
            ignore_downstream_trigger_rules=False,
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

        check_policy >> extract_task
        policy_extract_pairs.append((check_policy, extract_task))

    pair_batches = []
    for i in range(0, len(policy_extract_pairs), BATCH_SIZE):
        pair_batches.append(policy_extract_pairs[i : i + BATCH_SIZE])

    # ----- 3. Transform: dbt run (union models, pool restricted) -----
    dbt_run = BashOperator(
        task_id="dbt_run",
        bash_command=build_dbt_run_bash_command(pipeline_cfg.all_dbt_models),
        trigger_rule="none_failed",
        pool="dbt_pool",
        on_success_callback=audit_on_task_success,
        on_failure_callback=audit_on_task_failure,
    )

    # ----- 4. Selective Power BI refresh per dashboard -----
    refresh_end_tasks = []

    for member in pipeline_cfg.members:
        if not member.powerbi_workspace_id or not member.powerbi_dataset_id:
            continue

        dash_code = member.dashboard_code

        def _make_refresh_check(m=member):
            def _check(**context):
                return should_refresh_powerbi_dataset(
                    dashboard_code=m.dashboard_code,
                    refresh_interval_minutes=m.refresh_interval_minutes,
                )
            return _check

        def _make_refresh_func(m=member):
            def _refresh(**context):
                return common_refresh_powerbi_dataset(
                    m.powerbi_workspace_id,
                    m.powerbi_dataset_id,
                    **context,
                )
            return _refresh

        check_refresh = ShortCircuitOperator(
            task_id=f"check_refresh_{dash_code}",
            python_callable=_make_refresh_check(),
            ignore_downstream_trigger_rules=False,
            on_success_callback=audit_on_task_success,
            on_failure_callback=audit_on_task_failure,
        )

        refresh_task = PythonOperator(
            task_id=f"refresh_powerbi_{dash_code}",
            python_callable=_make_refresh_func(),
            trigger_rule="none_failed",
            on_success_callback=audit_on_task_success,
            on_failure_callback=audit_on_task_failure,
        )

        dbt_run >> check_refresh >> refresh_task
        refresh_end_tasks.append(refresh_task)

    # ----- 5. End -----
    end = BashOperator(
        task_id="end",
        bash_command='echo "==== END CONSOLIDATED PIPELINE ===="',
        trigger_rule="none_failed",
        on_success_callback=audit_on_task_success,
        on_failure_callback=audit_on_task_failure,
    )

    # ----- 6. Dependencies -----
    if policy_extract_pairs:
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

        previous_gate >> dbt_run
    else:
        start >> dbt_run

    if refresh_end_tasks:
        refresh_end_tasks >> end
    else:
        dbt_run >> end


consolidated_pipeline_dag = consolidated_pipeline()
