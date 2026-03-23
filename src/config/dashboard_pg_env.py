"""
Tham số Postgres dùng chung cho Dashboard Config App (Flask) và DQ service.

Khi DASHBOARD_CONFIG_PG_HOST / POWER_SERVICE_PG_HOST để trống, libpq/psycopg2
sẽ thử Unix socket thay vì TCP — gây lỗi "No such file or directory".
Module này luôn đảm bảo có host TCP (fallback 127.0.0.1).
"""

from __future__ import annotations

import os
from typing import NamedTuple


class DashboardPgSettings(NamedTuple):
    host: str
    port: int
    dbname: str
    user: str
    password: str
    schema: str


def resolve_dashboard_pg_settings() -> DashboardPgSettings:
    host = (
        os.getenv("DASHBOARD_CONFIG_PG_HOST")
        or os.getenv("POWER_SERVICE_PG_HOST")
        or os.getenv("POSTGRES_HOST")
        or "127.0.0.1"
    ).strip() or "127.0.0.1"

    port = int(
        os.getenv("DASHBOARD_CONFIG_PG_PORT")
        or os.getenv("POWER_SERVICE_PG_PORT")
        or os.getenv("POSTGRES_PORT")
        or "5432"
    )

    dbname = (
        os.getenv("DASHBOARD_CONFIG_PG_DB")
        or os.getenv("POWER_SERVICE_PG_DB")
        or os.getenv("POSTGRES_DB")
        or "postgres"
    )

    user = (
        os.getenv("DASHBOARD_CONFIG_PG_USER")
        or os.getenv("POWER_SERVICE_PG_USER")
        or os.getenv("POSTGRES_USER")
        or "postgres"
    ).strip() or "postgres"

    password = (
        os.getenv("DASHBOARD_CONFIG_PG_PASSWORD")
        or os.getenv("POWER_SERVICE_PG_PASSWORD")
        or os.getenv("POSTGRES_PASSWORD")
        or "postgres"
    )

    schema = (
        os.getenv("DASHBOARD_CONFIG_PG_SCHEMA")
        or os.getenv("POWER_SERVICE_PG_SCHEMA")
        or "public"
    )

    return DashboardPgSettings(
        host=host,
        port=port,
        dbname=dbname,
        user=user,
        password=password,
        schema=schema,
    )
