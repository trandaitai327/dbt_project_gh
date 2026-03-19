"""
Utility script: Export danh sách Power BI datasets trong một workspace
và lưu metadata vào Postgres DWH (overwrite mode).

Script này tương tự như export_airbyte_connections:
- Có thể chạy độc lập: python -m jobs.export_powerbi_datasets
- Thường chạy bên trong container Airflow.

Cấu hình cần thiết:
- Power BI (Azure AD + workspace):
  + POWER_BI_TENANT_ID
  + POWER_BI_CLIENT_ID
  + POWER_BI_CLIENT_SECRET
  + POWER_BI_WORKSPACE_ID
  (có thể set nhanh qua file power_service.env)

- Postgres DWH (có thể override qua env, hoặc dùng default):
  + POWER_SERVICE_PG_HOST      (default: 172.17.90.120)
  + POWER_SERVICE_PG_PORT      (default: 5432)
  + POWER_SERVICE_PG_DB        (default: postgres)
  + POWER_SERVICE_PG_USER      (default: postgres)
  + POWER_SERVICE_PG_PASSWORD  (default: postgres)
  + POWER_SERVICE_PG_SCHEMA    (default: dbo)
  + POWER_SERVICE_PG_TABLE     (default: powerbi_datasets)
"""

from __future__ import annotations

import json
import os
from typing import Any, Dict, List

import psycopg2
from psycopg2 import sql
from psycopg2.extras import execute_values
import requests
import re


def get_powerbi_credentials() -> tuple[str, str, str]:
    """
    Lấy thông tin credential Power BI từ biến môi trường.
    """
    tenant_id = os.getenv("POWER_BI_TENANT_ID")
    client_id = os.getenv("POWER_BI_CLIENT_ID")
    client_secret = os.getenv("POWER_BI_CLIENT_SECRET")

    if not tenant_id or not client_id or not client_secret:
        raise RuntimeError(
            "Thiếu thông tin POWER_BI_TENANT_ID / POWER_BI_CLIENT_ID / POWER_BI_CLIENT_SECRET. "
            "Vui lòng set trong power_service.env hoặc env hiện tại."
        )

    return tenant_id, client_id, client_secret


def get_powerbi_workspace_ids() -> List[str]:
    """
    Lấy danh sách workspace_id từ biến môi trường POWER_BI_WORKSPACE_ID.

    - Cho phép cấu hình dạng list, phân tách bởi: dấu phẩy, chấm phẩy hoặc khoảng trắng.
      Ví dụ:
        POWER_BI_WORKSPACE_ID="id1,id2;id3  id4"
    """
    raw = os.getenv("POWER_BI_WORKSPACE_ID", "").strip()
    if not raw:
        raise RuntimeError(
            "Thiếu POWER_BI_WORKSPACE_ID. Vui lòng set trong power_service.env hoặc env hiện tại.\n"
            "Có thể là 1 hoặc nhiều workspaceId, phân tách bởi dấu phẩy / chấm phẩy / khoảng trắng."
        )

    parts = re.split(r"[,\s;]+", raw)
    workspace_ids = [p for p in parts if p]
    if not workspace_ids:
        raise RuntimeError(
            "POWER_BI_WORKSPACE_ID không chứa workspaceId hợp lệ. "
            "Vui lòng kiểm tra lại định dạng."
        )
    return workspace_ids


def fetch_powerbi_access_token(timeout: int = 60) -> str:
    """
    Lấy access token từ Azure AD dùng client credentials flow.
    """
    tenant_id, client_id, client_secret = get_powerbi_credentials()
    token_url = f"https://login.microsoftonline.com/{tenant_id}/oauth2/v2.0/token"

    data = {
        "grant_type": "client_credentials",
        "client_id": client_id,
        "client_secret": client_secret,
        "scope": "https://analysis.windows.net/powerbi/api/.default",
    }

    resp = requests.post(token_url, data=data, timeout=timeout)
    resp.raise_for_status()
    payload = resp.json()
    access_token = payload.get("access_token")
    if not access_token:
        raise RuntimeError(
            "Không tìm thấy access_token trong response từ Azure AD. "
            "Vui lòng kiểm tra lại credential Power BI."
        )
    return access_token


def _get_workspace_name_map(
    access_token: str,
    timeout: int = 60,
) -> Dict[str, str]:
    """
    Lấy mapping workspace_id -> workspace_name để lưu kèm cho dễ đọc.
    """
    base_url = "https://api.powerbi.com/v1.0/myorg"
    url = f"{base_url}/groups"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
    }
    resp = requests.get(url, headers=headers, timeout=timeout)
    resp.raise_for_status()
    payload = resp.json()
    groups = payload.get("value", [])
    return {g.get("id"): g.get("name") for g in groups if g.get("id")}


def list_powerbi_datasets(timeout: int = 60) -> List[Dict[str, Any]]:
    """
    Lấy danh sách datasets từ tất cả workspace được cấu hình.

    - POWER_BI_WORKSPACE_ID: có thể là 1 hoặc nhiều workspaceId.
    - Mỗi dataset sẽ được enrich thêm:
        + workspaceId
        + workspaceName (nếu tra được từ API /groups)
    """
    workspace_ids = get_powerbi_workspace_ids()
    access_token = fetch_powerbi_access_token(timeout=timeout)

    base_url = "https://api.powerbi.com/v1.0/myorg"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
    }

    # Lấy tên workspace cho dễ đọc
    workspace_name_map = _get_workspace_name_map(access_token, timeout=timeout)

    all_datasets: List[Dict[str, Any]] = []

    for workspace_id in workspace_ids:
        url = f"{base_url}/groups/{workspace_id}/datasets"
        resp = requests.get(url, headers=headers, timeout=timeout)
        resp.raise_for_status()

        payload = resp.json()
        datasets = payload.get("value", []) or []

        workspace_name = workspace_name_map.get(workspace_id)

        for ds in datasets:
            # enrich thêm thông tin workspace
            ds_copy = dict(ds)  # tránh mutate payload gốc
            ds_copy["workspaceId"] = workspace_id
            ds_copy["workspaceName"] = workspace_name
            all_datasets.append(ds_copy)

    return all_datasets


def upsert_datasets_to_postgres(datasets: List[Dict[str, Any]]) -> None:
    """
    Ghi (overwrite) danh sách Power BI datasets vào Postgres DWH.
    """
    pg_host = os.getenv("POWER_SERVICE_PG_HOST", "172.17.90.120")
    pg_port = int(os.getenv("POWER_SERVICE_PG_PORT", "5432"))
    pg_db = os.getenv("POWER_SERVICE_PG_DB", "postgres")
    pg_user = os.getenv("POWER_SERVICE_PG_USER", "postgres")
    pg_password = os.getenv("POWER_SERVICE_PG_PASSWORD", "postgres")
    pg_schema = os.getenv("POWER_SERVICE_PG_SCHEMA", "dbo")
    pg_table = os.getenv("POWER_SERVICE_PG_TABLE", "powerbi_datasets")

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

                # 2) Đảm bảo table tồn tại (bao gồm workspace_name)
                cur.execute(
                    sql.SQL(
                        """
                        CREATE TABLE IF NOT EXISTS {}.{} (
                            dataset_id         TEXT PRIMARY KEY,
                            name               TEXT,
                            workspace_id       TEXT,
                            workspace_name     TEXT,
                            configured_by      TEXT,
                            add_rows_api       BOOLEAN,
                            created_date       TIMESTAMPTZ NULL
                        )
                        """
                    ).format(sql.Identifier(pg_schema), sql.Identifier(pg_table))
                )

                # Đảm bảo cột workspace_name tồn tại ngay cả khi table đã được tạo từ version cũ
                cur.execute(
                    sql.SQL(
                        "ALTER TABLE {}.{} "
                        "ADD COLUMN IF NOT EXISTS workspace_name TEXT"
                    ).format(sql.Identifier(pg_schema), sql.Identifier(pg_table))
                )

                # 3) Overwrite: TRUNCATE trước
                cur.execute(
                    sql.SQL("TRUNCATE TABLE {}.{}").format(
                        sql.Identifier(pg_schema), sql.Identifier(pg_table)
                    )
                )

                if not datasets:
                    return

                # 4) Chuẩn bị dữ liệu để insert
                rows = []
                for ds in datasets:
                    rows.append(
                        (
                            ds.get("id"),
                            ds.get("name"),
                            ds.get("workspaceId"),
                            ds.get("workspaceName"),
                            ds.get("configuredBy"),
                            ds.get("addRowsAPIEnabled"),
                            ds.get("createdDate"),
                        )
                    )

                insert_query = sql.SQL(
                    """
                    INSERT INTO {}.{} (
                        dataset_id,
                        name,
                        workspace_id,
                        workspace_name,
                        configured_by,
                        add_rows_api,
                        created_date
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
    """
    try:
        datasets = list_powerbi_datasets()
        upsert_datasets_to_postgres(datasets)
        print(json.dumps(datasets, indent=2, ensure_ascii=False))
    except Exception as exc:  # pragma: no cover
        import sys
        import traceback

        print("Error while exporting Power BI datasets:", file=sys.stderr)
        print(str(exc), file=sys.stderr)
        print(traceback.format_exc(), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":  # pragma: no cover
    main()

