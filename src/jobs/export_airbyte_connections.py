"""
Utility script: Export danh sách Airbyte connections (name, connectionId)
về stdout (hoặc sau này có thể ghi ra file JSON/YAML).

Script này được thiết kế để:
- Có thể chạy độc lập (python -m jobs.export_airbyte_connections).
- Hoặc được gọi từ một DAG Airflow (ví dụ qua PythonOperator) nếu cần tự động hoá.

Để tối đa tái sử dụng, script dùng Airflow Connection kiểu 'airbyte'
thông qua AirbyteHookWithTest đã được định nghĩa trong plugins.
"""

from __future__ import annotations

import json
import os
from typing import Any, Dict, List

import psycopg2
from psycopg2 import sql
from psycopg2.extras import execute_values
import requests

from plugins.airbyte_test_plugin import AirbyteHookWithTest

# Trạng thái connection từ Airbyte API (OSS/Cloud): chỉ ghi DB các connection còn bật.
_DISABLED_CONNECTION_STATUSES = frozenset(
    {
        "INACTIVE",
        "DEPRECATED",
        "DISABLED",
    }
)


def is_airbyte_connection_enabled(conn: Dict[str, Any]) -> bool:
    """
    Trả về True nếu connection được coi là đang bật (sync được phép chạy).

    Airbyte thường trả ``status`` dạng enum (ví dụ ACTIVE / INACTIVE). Connection tắt
    trong UI thường có status inactive.
    """
    status = conn.get("status")
    if status is None or status == "":
        return True
    normalized = str(status).strip().upper()
    return normalized not in _DISABLED_CONNECTION_STATUSES


def _get_basic_auth() -> tuple[str, str] | None:
    """
    Lấy thông tin Basic Auth (nếu được cấu hình) cho Airbyte API.

    Sử dụng biến môi trường:
    - AIRBYTE_BASIC_USER
    - AIRBYTE_BASIC_PASSWORD
    """
    user = os.getenv("AIRBYTE_BASIC_USER")
    password = os.getenv("AIRBYTE_BASIC_PASSWORD")
    if user and password:
        return user, password
    return None


def get_airbyte_base_url(airbyte_conn_id: str = "airbyte_connection") -> str:
    """
    Lấy base URL của Airbyte server từ Airflow Connection.

    - Sử dụng lại logic trong AirbyteHookWithTest để tránh trùng lặp cấu hình.
    """
    hook = AirbyteHookWithTest(airbyte_conn_id=airbyte_conn_id)
    return hook.get_conn()


def list_workspaces(
    airbyte_conn_id: str = "airbyte_connection",
    timeout: int = 30,
) -> List[Dict[str, Any]]:
    """
    Gọi Airbyte API để lấy danh sách workspaces.

    Endpoint (OSS/self-hosted điển hình):
      POST {base_url}/api/v1/workspaces/list
    """
    base_url = get_airbyte_base_url(airbyte_conn_id)
    url = f"{base_url}/api/v1/workspaces/list"

    response = requests.post(
        url,
        json={},
        headers={"Content-Type": "application/json"},
        auth=_get_basic_auth(),
        timeout=timeout,
    )
    response.raise_for_status()

    payload = response.json()
    return payload.get("workspaces", [])


def resolve_workspace_id(
    airbyte_conn_id: str = "airbyte_connection",
    timeout: int = 30,
) -> str:
    """
    Xác định workspaceId để dùng cho /connections/list:
    - Ưu tiên biến môi trường AIRBYTE_WORKSPACE_ID.
    - Nếu không có, gọi /workspaces/list và lấy workspace đầu tiên.
    """
    env_workspace_id = os.getenv("AIRBYTE_WORKSPACE_ID")
    if env_workspace_id:
        return env_workspace_id

    workspaces = list_workspaces(airbyte_conn_id=airbyte_conn_id, timeout=timeout)
    if not workspaces:
        raise RuntimeError(
            "Không tìm thấy workspace nào từ Airbyte API. "
            "Vui lòng kiểm tra token / quyền truy cập, "
            "hoặc set env AIRBYTE_WORKSPACE_ID."
        )

    workspace_id = workspaces[0].get("workspaceId")
    if not workspace_id:
        raise RuntimeError(
            "Workspace đầu tiên không có workspaceId hợp lệ. "
            "Response API có thể không đúng format mong đợi."
        )

    return workspace_id


def list_airbyte_connections(
    airbyte_conn_id: str = "airbyte_connection",
    timeout: int = 30,
) -> List[Dict[str, Any]]:
    """
    Gọi Airbyte API để lấy danh sách connections trong một workspace.

    Chỉ trả về connection đang bật (``status`` không thuộc inactive/deprecated/disabled).

    Endpoint (OSS/self-hosted điển hình):
      POST {base_url}/api/v1/connections/list

    Body yêu cầu:
      { "workspaceId": "<uuid>" }

    Trả về list các object chứa ít nhất:
      - connectionId
      - name
    """
    base_url = get_airbyte_base_url(airbyte_conn_id)
    workspace_id = resolve_workspace_id(
        airbyte_conn_id=airbyte_conn_id,
        timeout=timeout,
    )

    url = f"{base_url}/api/v1/connections/list"
    body = {"workspaceId": workspace_id}

    response = requests.post(
        url,
        json=body,
        headers={"Content-Type": "application/json"},
        auth=_get_basic_auth(),
        timeout=timeout,
    )
    response.raise_for_status()

    payload = response.json()
    connections = payload.get("connections", [])
    connections = [c for c in connections if is_airbyte_connection_enabled(c)]

    # Chỉ giữ lại các field quan trọng, tránh log ra quá nhiều noise
    simplified: List[Dict[str, Any]] = []
    for conn in connections:
        simplified.append(
            {
                "name": conn.get("name"),
                "connectionId": conn.get("connectionId"),
                # Có thể giữ thêm vài field hữu ích:
                "status": conn.get("status"),
                "sourceId": conn.get("sourceId"),
                "destinationId": conn.get("destinationId"),
                "source": conn.get("source", {}).get("name")
                if isinstance(conn.get("source"), dict)
                else None,
                "destination": conn.get("destination", {}).get("name")
                if isinstance(conn.get("destination"), dict)
                else None,
            }
        )

    return simplified


def upsert_connections_to_postgres(connections: List[Dict[str, Any]]) -> None:
    """
    Ghi (overwrite) danh sách connections vào bảng Postgres trong DWH.

    - Kết nối tới Postgres bằng thông tin được cung cấp (hoặc env override nếu cần sau này).
    - Tạo schema/table nếu chưa tồn tại.
    - TRUNCATE bảng trước rồi INSERT toàn bộ (overwrite mode).
    """
    # Thông tin kết nối cố định theo yêu cầu bài toán
    pg_host = os.getenv("AIRBYTE_CONN_PG_HOST", "")
    pg_port = int(os.getenv("AIRBYTE_CONN_PG_PORT", "5432"))
    pg_db = os.getenv("AIRBYTE_CONN_PG_DB", "postgres")
    pg_user = os.getenv("AIRBYTE_CONN_PG_USER", "")
    pg_password = os.getenv("AIRBYTE_CONN_PG_PASSWORD", "")
    pg_schema = os.getenv("AIRBYTE_CONN_PG_SCHEMA", "dbo")
    pg_table = os.getenv("AIRBYTE_CONN_PG_TABLE", "airbyte_connections")

    conn = psycopg2.connect(
        host=pg_host,
        port=pg_port,
        dbname=pg_db,
        user=pg_user,
        password=pg_password,
    )

    try:
        with conn:
            with conn.cursor() as cur:
                # 1) Đảm bảo schema tồn tại
                cur.execute(
                    sql.SQL("CREATE SCHEMA IF NOT EXISTS {}").format(
                        sql.Identifier(pg_schema)
                    )
                )

                # 2) Đảm bảo table tồn tại
                cur.execute(
                    sql.SQL(
                        """
                        CREATE TABLE IF NOT EXISTS {}.{} (
                            connection_id      TEXT PRIMARY KEY,
                            name               TEXT,
                            status             TEXT,
                            source_id          TEXT,
                            destination_id     TEXT,
                            source_name        TEXT,
                            destination_name   TEXT
                        )
                        """
                    ).format(sql.Identifier(pg_schema), sql.Identifier(pg_table))
                )

                # 3) Overwrite mode: TRUNCATE trước khi insert
                cur.execute(
                    sql.SQL("TRUNCATE TABLE {}.{}").format(
                        sql.Identifier(pg_schema), sql.Identifier(pg_table)
                    )
                )

                if not connections:
                    return

                # 4) Bulk insert
                rows = [
                    (
                        c.get("connectionId"),
                        c.get("name"),
                        c.get("status"),
                        c.get("sourceId"),
                        c.get("destinationId"),
                        c.get("source"),
                        c.get("destination"),
                    )
                    for c in connections
                ]

                insert_query = sql.SQL(
                    """
                    INSERT INTO {}.{} (
                        connection_id,
                        name,
                        status,
                        source_id,
                        destination_id,
                        source_name,
                        destination_name
                    )
                    VALUES %s
                    """
                ).format(sql.Identifier(pg_schema), sql.Identifier(pg_table))

                execute_values(cur, insert_query.as_string(conn), rows)
    finally:
        conn.close()


def main() -> None:
    """
    Entry-point khi chạy script trực tiếp.

    In ra danh sách connections dưới dạng JSON (pretty) để:
      - Dev có thể copy/paste sang file config (ví dụ airbyte_common.py).
      - Hoặc redirect sang file khác để xử lý tiếp.
    """
    try:
        connections = list_airbyte_connections()
        # Ghi ra Postgres (overwrite mode)
        upsert_connections_to_postgres(connections)
        # Đồng thời in ra stdout để người dùng vẫn có thể xem/copy JSON nếu muốn
        print(json.dumps(connections, indent=2, ensure_ascii=False))
    except Exception as exc:  # pragma: no cover - utility script
        # In lỗi ra stderr nhưng không raise lại để việc chạy CLI thân thiện hơn.
        import sys
        import traceback

        print("Error while exporting Airbyte connections:", file=sys.stderr)
        print(str(exc), file=sys.stderr)
        print(traceback.format_exc(), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":  # pragma: no cover - CLI guard
    main()

