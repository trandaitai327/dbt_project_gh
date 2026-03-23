"""
Utility script: Export chi tiết ingestion (theo từng stream/table) của Airbyte connections
và lưu vào Postgres DWH (overwrite mode).

Mục tiêu:
- Bổ sung chi tiết cho bảng `dbo.airbyte_connections` đã có:
  + Mỗi dòng tương ứng với một stream (bảng) trong một connection.
  + Có relationship với `dbo.airbyte_connections` qua connection_id.
  + Lưu thêm thông tin source (source name, host:port/database).

Thiết kế bảng:
- dbo.airbyte_ingestion_tables
  - id                    BIGSERIAL PK
  - connection_id         TEXT          (FK logic tới dbo.airbyte_connections.connection_id)
  - connection_name       TEXT
  - source_id             TEXT
  - source_name           TEXT
  - source_host           TEXT
  - source_port           INTEGER NULL
  - source_database       TEXT
  - stream_name           TEXT
  - stream_namespace      TEXT
  - sync_mode             TEXT
  - destination_sync_mode TEXT
  - cursor_field          JSONB NULL
  - primary_key           JSONB NULL
  - raw_json              JSONB NULL    (payload gốc của stream để debug)

Env config:
- Dùng lại config kết nối Postgres của export_airbyte_connections:
  + AIRBYTE_CONN_PG_HOST      (default: 172.17.90.120)
  + AIRBYTE_CONN_PG_PORT      (default: 5432)
  + AIRBYTE_CONN_PG_DB        (default: postgres)
  + AIRBYTE_CONN_PG_USER      (default: postgres)
  + AIRBYTE_CONN_PG_PASSWORD  (default: postgres)
  + AIRBYTE_CONN_PG_SCHEMA    (default: dbo)
  + AIRBYTE_CONN_PG_TABLE_INGESTION (default: airbyte_ingestion_tables)

- Airbyte API:
  + Dùng Airflow Connection 'airbyte_connection' qua AirbyteHookWithTest để lấy base_url.
  + Basic Auth qua:
      AIRBYTE_BASIC_USER
      AIRBYTE_BASIC_PASSWORD

API sử dụng:
- POST /api/v1/connections/list   (theo workspaceId)
- POST /api/v1/sources/list       (để lấy thông tin source + config)
"""

from __future__ import annotations

import json
import os
from typing import Any, Dict, List, Tuple

import psycopg2
from psycopg2 import sql
from psycopg2.extras import execute_values
import requests

from plugins.airbyte_test_plugin import AirbyteHookWithTest
from jobs.export_airbyte_connections import (  # tái sử dụng helper
    get_airbyte_base_url,
    _get_basic_auth,  # type: ignore[attr-defined]
    resolve_workspace_id,
    is_airbyte_connection_enabled,
)


def _list_connections_raw(
    airbyte_conn_id: str = "airbyte_connection",
    timeout: int = 30,
) -> List[Dict[str, Any]]:
    """
    Lấy full payload connections từ Airbyte API (không simplify).

    Chỉ giữ các connection đang bật (cùng tiêu chí ``is_airbyte_connection_enabled``).
    """
    base_url = get_airbyte_base_url(airbyte_conn_id)
    workspace_id = resolve_workspace_id(airbyte_conn_id=airbyte_conn_id, timeout=timeout)

    url = f"{base_url}/api/v1/connections/list"
    body = {"workspaceId": workspace_id}

    resp = requests.post(
        url,
        json=body,
        headers={"Content-Type": "application/json"},
        auth=_get_basic_auth(),
        timeout=timeout,
    )
    resp.raise_for_status()

    payload = resp.json()
    conns = payload.get("connections", []) or []
    return [c for c in conns if is_airbyte_connection_enabled(c)]


def _list_sources_map(
    airbyte_conn_id: str = "airbyte_connection",
    timeout: int = 30,
) -> Dict[str, Dict[str, Any]]:
    """
    Lấy danh sách sources và trả về mapping sourceId -> source payload.

    Sử dụng public API:
      GET /api/public/v1/sources

    Cấu trúc response (rút gọn):
    {
      "data": [
        {
          "sourceId": "...",
          "name": "Microsoft SQL Server (MSSQL) Production",
          "sourceType": "mssql",
          "definitionId": "...",
          "workspaceId": "...",
          "configuration": {
              "host": "<MSSQL_HOST>",
              "port": 1433,
              "database": "Production",
              ...
          }
        },
        ...
      ]
    }
    """
    hook = AirbyteHookWithTest(airbyte_conn_id=airbyte_conn_id)
    base_url = hook.get_conn()

    url = f"{base_url}/api/public/v1/sources"

    resp = requests.get(
        url,
        headers={"Content-Type": "application/json"},
        auth=_get_basic_auth(),
        timeout=timeout,
    )
    resp.raise_for_status()

    payload = resp.json()
    sources = payload.get("data", []) or []

    src_map: Dict[str, Dict[str, Any]] = {}
    for src in sources:
        src_id = src.get("sourceId")
        if src_id:
            src_map[src_id] = src
    return src_map


def _extract_source_connection_info(source: Dict[str, Any]) -> Tuple[str, str | None, int | None, str | None]:
    """
    Từ payload source, cố gắng trích:
    - source_name
    - host
    - port
    - database

    Lưu ý: cấu trúc config tuỳ thuộc connector và tuỳ API (sources/list vs embedded source),
    nên hàm này là best-effort và hỗ trợ nhiều dạng nesting khác nhau.
    """
    # Tên source: lấy trực tiếp từ "name"
    source_name = source.get("name") or source.get("sourceName")

    # Trong Airbyte OSS (public API /api/public/v1/sources),
    # cấu hình kết nối nằm dưới source["configuration"].
    # Một số trường hợp khác có thể dùng connectionConfiguration.
    config = (
        source.get("configuration")
        or source.get("connectionConfiguration")
        or {}
    )

    # Host / port / database từ configuration
    host = config.get("host") or config.get("server") or config.get("hostname")

    port_raw = config.get("port") or config.get("port_number")
    try:
        port = int(port_raw) if port_raw is not None else None
    except (TypeError, ValueError):
        port = None

    database = (
        config.get("database")
        or config.get("dbname")
        or config.get("db")
        or config.get("schema")  # một số connector dùng schema thay vì database
    )

    return source_name, host, port, database


def _get_pg_conn():
    pg_host = os.getenv("AIRBYTE_CONN_PG_HOST", "")
    pg_port = int(os.getenv("AIRBYTE_CONN_PG_PORT", "5432"))
    pg_db = os.getenv("AIRBYTE_CONN_PG_DB", "postgres")
    pg_user = os.getenv("AIRBYTE_CONN_PG_USER", "")
    pg_password = os.getenv("AIRBYTE_CONN_PG_PASSWORD", "")

    return psycopg2.connect(
        host=pg_host,
        port=pg_port,
        dbname=pg_db,
        user=pg_user,
        password=pg_password,
    )


def _ensure_ingestion_table(cur, schema: str, table: str) -> None:
    """
    Tạo schema + bảng ingestion nếu chưa tồn tại.
    """
    cur.execute(
        sql.SQL("CREATE SCHEMA IF NOT EXISTS {}").format(sql.Identifier(schema))
    )

    cur.execute(
        sql.SQL(
            """
            CREATE TABLE IF NOT EXISTS {}.{} (
                id                    BIGSERIAL PRIMARY KEY,
                connection_id         TEXT,
                connection_name       TEXT,
                source_id             TEXT,
                source_name           TEXT,
                source_host           TEXT,
                source_port           INTEGER,
                source_database       TEXT,
                stream_name           TEXT,
                stream_namespace      TEXT,
                sync_mode             TEXT,
                destination_sync_mode TEXT,
                cursor_field          JSONB,
                primary_key           JSONB,
                raw_json              JSONB
            )
            """
        ).format(sql.Identifier(schema), sql.Identifier(table))
    )


def upsert_ingestion_tables_to_postgres(
    ingestion_rows: List[Tuple[Any, ...]],
) -> None:
    """
    Ghi (overwrite) danh sách ingestion rows vào Postgres.
    """
    schema = os.getenv("AIRBYTE_CONN_PG_SCHEMA", "dbo")
    table = os.getenv("AIRBYTE_CONN_PG_TABLE_INGESTION", "airbyte_ingestion_tables")

    conn = _get_pg_conn()
    try:
        with conn:
            with conn.cursor() as cur:
                _ensure_ingestion_table(cur, schema, table)

                # Overwrite: TRUNCATE trước
                cur.execute(
                    sql.SQL("TRUNCATE TABLE {}.{}").format(
                        sql.Identifier(schema), sql.Identifier(table)
                    )
                )

                if not ingestion_rows:
                    return

                insert_query = sql.SQL(
                    """
                    INSERT INTO {}.{} (
                        connection_id,
                        connection_name,
                        source_id,
                        source_name,
                        source_host,
                        source_port,
                        source_database,
                        stream_name,
                        stream_namespace,
                        sync_mode,
                        destination_sync_mode,
                        cursor_field,
                        primary_key,
                        raw_json
                    )
                    VALUES %s
                    """
                ).format(sql.Identifier(schema), sql.Identifier(table))

                execute_values(cur, insert_query.as_string(conn), ingestion_rows)
    finally:
        conn.close()


def build_ingestion_rows(
    connections: List[Dict[str, Any]],
    sources_map: Dict[str, Dict[str, Any]],
) -> List[Tuple[Any, ...]]:
    """
    Từ danh sách connections và sources, build các dòng ingestion cho mỗi stream.
    """
    rows: List[Tuple[Any, ...]] = []

    for conn_obj in connections:
        connection_id = conn_obj.get("connectionId")
        connection_name = conn_obj.get("name")
        source_id = conn_obj.get("sourceId")

        source_payload = sources_map.get(source_id or "")
        source_name = None
        source_host = None
        source_port = None
        source_database = None

        if source_payload:
            source_name, source_host, source_port, source_database = (
                _extract_source_connection_info(source_payload)
            )

        sync_catalog = conn_obj.get("syncCatalog") or {}
        streams = sync_catalog.get("streams") or []

        for stream_entry in streams:
            stream = stream_entry.get("stream") or {}
            config = stream_entry.get("config") or {}

            stream_name = stream.get("name")
            stream_namespace = stream.get("namespace")

            sync_mode = config.get("syncMode")
            destination_sync_mode = config.get("destinationSyncMode")
            cursor_field = config.get("cursorField")
            primary_key = config.get("primaryKey")

            raw_json = stream_entry  # full payload cho debugging

            rows.append(
                (
                    connection_id,
                    connection_name,
                    source_id,
                    source_name,
                    source_host,
                    source_port,
                    source_database,
                    stream_name,
                    stream_namespace,
                    sync_mode,
                    destination_sync_mode,
                    json.dumps(cursor_field) if cursor_field is not None else None,
                    json.dumps(primary_key) if primary_key is not None else None,
                    json.dumps(raw_json),
                )
            )

    return rows


def main() -> None:
    """
    Entry-point khi chạy script trực tiếp.
    """
    try:
        connections = _list_connections_raw()
        sources_map = _list_sources_map()
        ingestion_rows = build_ingestion_rows(connections, sources_map)
        upsert_ingestion_tables_to_postgres(ingestion_rows)

        # In ra JSON cho mục đích debug / inspect nếu cần
        print(json.dumps({"rows_inserted": len(ingestion_rows)}, indent=2, ensure_ascii=False))
    except Exception as exc:  # pragma: no cover
        import sys
        import traceback

        print("Error while exporting Airbyte ingestion tables:", file=sys.stderr)
        print(str(exc), file=sys.stderr)
        print(traceback.format_exc(), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":  # pragma: no cover
    main()

