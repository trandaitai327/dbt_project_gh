"""
Power BI refresh policy cho consolidated pipeline.

Quyết định có nên trigger refresh Power BI dataset hay không,
dựa trên khoảng thời gian từ lần refresh thành công gần nhất.

Dùng bảng dbo.audit_task_execution để tra cứu lịch sử.
"""

from __future__ import annotations

import os
import logging
from datetime import datetime, timezone
from typing import Optional

from jobs.audit_logger import _get_audit_pg_conn


logger = logging.getLogger(__name__)


def _get_last_powerbi_refresh_time(
    dashboard_code: str,
) -> Optional[datetime]:
    """
    Lấy thời điểm end_date gần nhất mà task refresh_powerbi_<code>
    chạy thành công (bất kể dag_id nào).
    """
    conn = _get_audit_pg_conn()
    schema = os.getenv("AUDIT_PG_SCHEMA", "dbo")
    table = os.getenv("AUDIT_PG_TABLE", "audit_task_execution")

    task_pattern = f"refresh_powerbi_{dashboard_code}"

    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute(
                    f"""
                    SELECT MAX(end_date)
                    FROM {schema}.{table}
                    WHERE state = 'success'
                      AND task_id = %s
                    """,
                    (task_pattern,),
                )
                row = cur.fetchone()
                if not row or not row[0]:
                    return None
                last_end: datetime = row[0]
                if last_end.tzinfo is None:
                    last_end = last_end.replace(tzinfo=timezone.utc)
                return last_end
    except Exception:
        logger.warning(
            "Không thể đọc lịch sử refresh Power BI cho '%s', sẽ cho phép refresh.",
            dashboard_code,
            exc_info=True,
        )
        return None
    finally:
        conn.close()


def should_refresh_powerbi_dataset(
    dashboard_code: str,
    refresh_interval_minutes: int,
) -> bool:
    """
    Quyết định có nên refresh Power BI dataset cho dashboard này không.

    Logic:
      1. Nếu refresh_interval_minutes <= 0: luôn refresh.
      2. Nếu chưa có lần refresh thành công nào trong audit: refresh.
      3. Nếu khoảng cách từ lần refresh cuối >= refresh_interval_minutes: refresh.
      4. Ngược lại: skip.
    """
    if refresh_interval_minutes <= 0:
        logger.info(
            "[%s] refresh_interval_minutes=%d, luôn refresh.",
            dashboard_code,
            refresh_interval_minutes,
        )
        return True

    last_refresh = _get_last_powerbi_refresh_time(dashboard_code)
    if last_refresh is None:
        logger.info(
            "[%s] Chưa có lần refresh thành công nào, sẽ refresh.",
            dashboard_code,
        )
        return True

    now_utc = datetime.now(timezone.utc)
    diff_minutes = (now_utc - last_refresh).total_seconds() / 60.0

    if diff_minutes >= refresh_interval_minutes:
        logger.info(
            "[%s] Đã %.1f phút kể từ lần refresh cuối (interval=%d), sẽ refresh.",
            dashboard_code,
            diff_minutes,
            refresh_interval_minutes,
        )
        return True

    logger.info(
        "[%s] Mới %.1f phút kể từ lần refresh cuối (interval=%d), skip.",
        dashboard_code,
        diff_minutes,
        refresh_interval_minutes,
    )
    return False
