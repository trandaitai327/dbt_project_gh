from __future__ import annotations

import os
from dataclasses import dataclass, field
from typing import Dict, List, Optional

import psycopg2
from psycopg2.extras import RealDictCursor


@dataclass
class DashboardRuntimeConfig:
    """
    Cấu hình runtime dùng cho DAG (pipeline đơn lẻ cho 1 dashboard).

    - dbt_models: danh sách model sẽ được select trong dbt run.
    - airbyte_connections: mapping key -> connection_id để dùng trong AirbyteTriggerSyncOperator.
    """

    code: str
    dag_id: str
    schedule_interval: str
    powerbi_workspace_id: Optional[str]
    powerbi_dataset_id: Optional[str]
    is_active: bool
    dbt_target: Optional[str]
    dbt_models: List[str]
    airbyte_connections: Dict[str, str]


@dataclass
class PipelineMemberInfo:
    """Thông tin 1 dashboard thành viên trong consolidated pipeline."""

    dashboard_code: str
    dashboard_name: str
    powerbi_workspace_id: Optional[str]
    powerbi_dataset_id: Optional[str]
    refresh_interval_minutes: int


@dataclass
class PipelineRuntimeConfig:
    """
    Cấu hình runtime cho consolidated pipeline (gom nhiều dashboard).

    - all_airbyte_keys: union các Airbyte connection keys (deduped) từ tất cả members.
    - all_dbt_models: union các dbt models (deduped) từ tất cả members.
    - members: danh sách dashboard thành viên với thông tin Power BI refresh riêng.
    """

    code: str
    dag_id: str
    schedule_interval: str
    batch_size: int
    is_active: bool
    members: List[PipelineMemberInfo] = field(default_factory=list)
    all_airbyte_keys: List[str] = field(default_factory=list)
    all_dbt_models: List[str] = field(default_factory=list)


def _get_pg_connection():
    """
    Lấy connection tới Postgres chứa bảng config.

    Ưu tiên DASHBOARD_CONFIG_PG_*; fallback sang POWER_SERVICE_PG_*; cuối cùng là giá trị mặc định.
    """
    host = os.getenv("DASHBOARD_CONFIG_PG_HOST", os.getenv("POWER_SERVICE_PG_HOST", "172.17.90.120"))
    port = int(os.getenv("DASHBOARD_CONFIG_PG_PORT", os.getenv("POWER_SERVICE_PG_PORT", "5432")))
    db_name = os.getenv("DASHBOARD_CONFIG_PG_DB", os.getenv("POWER_SERVICE_PG_DB", "postgres"))
    user = os.getenv("DASHBOARD_CONFIG_PG_USER", os.getenv("POWER_SERVICE_PG_USER", "postgres"))
    password = os.getenv(
        "DASHBOARD_CONFIG_PG_PASSWORD",
        os.getenv("POWER_SERVICE_PG_PASSWORD", "postgres"),
    )
    schema = os.getenv("DASHBOARD_CONFIG_PG_SCHEMA", os.getenv("POWER_SERVICE_PG_SCHEMA", "public"))

    conn = psycopg2.connect(
        host=host,
        port=port,
        dbname=db_name,
        user=user,
        password=password,
    )
    # Đặt search_path để không phải prefix schema cho từng bảng
    with conn.cursor() as cur:
        cur.execute(f"SET search_path TO {schema}")
    return conn


def load_dashboard_config(code: str) -> DashboardRuntimeConfig:
    """
    Đọc config cho 1 dashboard theo code (ví dụ: 'quality_control').

    Sử dụng trong DAG:
        from config.dashboard_config_store import load_dashboard_config

        DASHBOARD_CODE = "quality_control"
        cfg = load_dashboard_config(DASHBOARD_CODE)
    """
    conn = _get_pg_connection()
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                """
                SELECT
                    id,
                    code,
                    dag_id,
                    schedule_interval,
                    powerbi_workspace_id,
                    powerbi_dataset_id,
                    is_active,
                    dbt_target
                FROM dashboard_config
                WHERE code = %s
                """,
                (code,),
            )
            row = cur.fetchone()
            if not row:
                raise RuntimeError(
                    f"Không tìm thấy cấu hình trong bảng dashboard_config với code='{code}'. "
                    "Hãy tạo cấu hình bằng Dashboard Config UI trước."
                )

            dashboard_id = row["id"]

            # dbt models
            cur.execute(
                """
                SELECT model_name
                FROM dashboard_dbt_models
                WHERE dashboard_id = %s
                ORDER BY order_index
                """,
                (dashboard_id,),
            )
            dbt_models = [r["model_name"] for r in cur.fetchall()]

            # Airbyte connections
            cur.execute(
                """
                SELECT key, connection_id
                FROM dashboard_airbyte_connections
                WHERE dashboard_id = %s
                """,
                (dashboard_id,),
            )
            airbyte_pairs: Dict[str, str] = {
                r["key"]: r["connection_id"] for r in cur.fetchall()
            }

        return DashboardRuntimeConfig(
            code=row["code"],
            dag_id=row["dag_id"],
            schedule_interval=row["schedule_interval"],
            powerbi_workspace_id=row["powerbi_workspace_id"],
            powerbi_dataset_id=row["powerbi_dataset_id"],
            is_active=row["is_active"],
             dbt_target=row.get("dbt_target"),
            dbt_models=dbt_models,
            airbyte_connections=airbyte_pairs,
        )
    finally:
        conn.close()


def load_pipeline_config(pipeline_code: str) -> PipelineRuntimeConfig:
    """
    Đọc config cho consolidated pipeline:
    1. Đọc pipeline_config theo code.
    2. Đọc tất cả dashboard members (pipeline_dashboard_members JOIN dashboard_config).
    3. Union tất cả Airbyte connection keys (từ dashboard_airbyte_connections).
    4. Union tất cả dbt models (từ dashboard_dbt_models).
    """
    conn = _get_pg_connection()
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                """
                SELECT id, code, dag_id, schedule_interval, batch_size, is_active
                FROM pipeline_config
                WHERE code = %s
                """,
                (pipeline_code,),
            )
            row = cur.fetchone()
            if not row:
                raise RuntimeError(
                    f"Không tìm thấy pipeline_config với code='{pipeline_code}'. "
                    "Hãy tạo pipeline bằng Dashboard Config UI trước."
                )

            pipeline_id = row["id"]

            cur.execute(
                """
                SELECT
                    pdm.refresh_interval_minutes,
                    dc.code   AS dashboard_code,
                    dc.name   AS dashboard_name,
                    dc.powerbi_workspace_id,
                    dc.powerbi_dataset_id
                FROM pipeline_dashboard_members pdm
                JOIN dashboard_config dc ON dc.id = pdm.dashboard_id
                WHERE pdm.pipeline_id = %s
                ORDER BY pdm.id
                """,
                (pipeline_id,),
            )
            member_rows = cur.fetchall()

            members: List[PipelineMemberInfo] = []
            dashboard_ids: List[int] = []
            for mr in member_rows:
                members.append(
                    PipelineMemberInfo(
                        dashboard_code=mr["dashboard_code"],
                        dashboard_name=mr["dashboard_name"],
                        powerbi_workspace_id=mr["powerbi_workspace_id"],
                        powerbi_dataset_id=mr["powerbi_dataset_id"],
                        refresh_interval_minutes=mr["refresh_interval_minutes"],
                    )
                )

            all_dashboard_codes = [m.dashboard_code for m in members]

            if not all_dashboard_codes:
                return PipelineRuntimeConfig(
                    code=row["code"],
                    dag_id=row["dag_id"],
                    schedule_interval=row["schedule_interval"],
                    batch_size=row["batch_size"] or 5,
                    is_active=row["is_active"],
                    members=members,
                    all_airbyte_keys=[],
                    all_dbt_models=[],
                )

            # Union Airbyte keys across all member dashboards
            cur.execute(
                """
                SELECT DISTINCT dac.key
                FROM dashboard_airbyte_connections dac
                JOIN dashboard_config dc ON dc.id = dac.dashboard_id
                WHERE dc.code = ANY(%s)
                ORDER BY dac.key
                """,
                (all_dashboard_codes,),
            )
            all_airbyte_keys = [r["key"] for r in cur.fetchall()]

            # Union dbt models across all member dashboards
            cur.execute(
                """
                SELECT DISTINCT ddm.model_name
                FROM dashboard_dbt_models ddm
                JOIN dashboard_config dc ON dc.id = ddm.dashboard_id
                WHERE dc.code = ANY(%s)
                ORDER BY ddm.model_name
                """,
                (all_dashboard_codes,),
            )
            all_dbt_models = [r["model_name"] for r in cur.fetchall()]

        return PipelineRuntimeConfig(
            code=row["code"],
            dag_id=row["dag_id"],
            schedule_interval=row["schedule_interval"],
            batch_size=row["batch_size"] or 5,
            is_active=row["is_active"],
            members=members,
            all_airbyte_keys=all_airbyte_keys,
            all_dbt_models=all_dbt_models,
        )
    finally:
        conn.close()
