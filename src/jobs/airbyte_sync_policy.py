"""
Airbyte sync policy utilities.

Mục tiêu:
- Cung cấp hàm quyết định có nên trigger Airbyte sync hay không cho từng task,
  dựa trên:
  + Trạng thái job hiện tại trên Airbyte (đang chạy hay không).
  + Khoảng thời gian tối thiểu giữa 2 lần sync thành công (last success interval).

Hiện tại dùng:
- Bảng audit dbo.audit_task_execution (ghi bởi jobs.audit_logger).
- Airbyte public API /api/public/v1/jobs?connectionId=...
- Basic Auth cho Airbyte API:
  + AIRBYTE_BASIC_USER
  + AIRBYTE_BASIC_PASSWORD
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import re
from typing import Optional, Tuple

import os
import time
import requests

from plugins.airbyte_test_plugin import AirbyteHookWithTest
from jobs.audit_logger import _get_audit_pg_conn  # type: ignore[attr-defined]
import logging


ACTIVE_JOB_STATUSES = {"running", "pending", "incomplete"}

DEFAULT_FILE_SOURCE_MIN_INTERVAL_MINUTES = 60 * 24 * 7  # 7 days


def _is_file_source(connection_name: Optional[str]) -> bool:
    """
    Heuristic: connection_name bắt đầu bằng 'file__' là nguồn file (ít thay đổi).
    """
    if not connection_name:
        return False
    return connection_name.strip().lower().startswith("file__")


def _extract_year(text: Optional[str]) -> Optional[int]:
    """
    Extract năm (YYYY) từ string nếu có (ví dụ: 'BagHeader2025', 'mssql__bag__2025').
    Chỉ nhận 2000-2099 để tránh bắt nhầm số khác.
    """
    if not text:
        return None
    matches = re.findall(r"(20\d{2})", str(text))
    if not matches:
        return None
    try:
        # dùng năm xuất hiện cuối cùng làm "version year"
        return int(matches[-1])
    except Exception:
        return None


def _is_archived(
    *,
    connection_name: Optional[str],
    stream_name: Optional[str] = None,
    now_year: Optional[int] = None,
) -> bool:
    """
    Archived heuristic (theo yêu cầu 'both'):
    - Nếu connection_name hoặc stream_name có năm < năm hiện tại -> archived.
    """
    effective_now_year = now_year or datetime.now(timezone.utc).year
    year_conn = _extract_year(connection_name)
    year_stream = _extract_year(stream_name)

    for y in (year_conn, year_stream):
        if y is not None and y < effective_now_year:
            return True
    return False


@dataclass(frozen=True)
class AirbyteSyncPolicyConfig:
    """
    Policy config cho 1 connection (đọc từ DB hoặc computed).
    """

    min_success_interval_hours: Optional[float]
    skip_sync: bool
    source: str  # 'db' | 'computed' | 'none'


def _get_airbyte_auth() -> Optional[tuple[str, str]]:
    """
    Lấy Basic Auth cho Airbyte API nếu được cấu hình.
    """
    user = os.getenv("AIRBYTE_BASIC_USER", "sevago@sip.com.vn")
    password = os.getenv("AIRBYTE_BASIC_PASSWORD", "sevago")
    if user and password:
        return user, password
    return None


def _fetch_latest_airbyte_job(
    connection_id: str,
    airbyte_conn_id: str = "airbyte_connection",
    timeout: int = 30,
) -> Optional[dict]:
    """
    Lấy job gần nhất của 1 connection từ Airbyte public API.

    API:
      /api/public/v1/jobs?connectionId=...&orderBy=updatedAt%7CDESC
    """
    hook = AirbyteHookWithTest(airbyte_conn_id=airbyte_conn_id)
    base_url = hook.get_conn()

    url = (
        f"{base_url}/api/public/v1/jobs"
        f"?connectionId={connection_id}&orderBy=updatedAt%7CDESC"
    )

    auth = _get_airbyte_auth()
    resp = requests.get(url, auth=auth, timeout=timeout)
    resp.raise_for_status()

    payload = resp.json()
    jobs = payload.get("data", []) or []
    if not jobs:
        return None

    return jobs[0]


def is_airbyte_connection_running(
    connection_id: str,
    airbyte_conn_id: str = "airbyte_connection",
    timeout: int = 30,
) -> bool:
    """
    Kiểm tra xem connection Airbyte hiện có job nào đang chạy hay không.
    """
    last_job = _fetch_latest_airbyte_job(
        connection_id=connection_id,
        airbyte_conn_id=airbyte_conn_id,
        timeout=timeout,
    )
    if not last_job:
        return False

    status = (last_job.get("status") or "").lower()
    return status in ACTIVE_JOB_STATUSES


def _get_last_success_end_time(
    connection_id: str,
) -> Optional[datetime]:
    """
    Lấy thời điểm end_date gần nhất mà connection này sync thành công (global),
    không phụ thuộc dag_id/task_id cụ thể nào.

    Dựa vào audit dbo.audit_task_execution.extra_json->>'airbyte_connection_id'.
    """
    conn = _get_audit_pg_conn()
    schema = os.getenv("AUDIT_PG_SCHEMA", "dbo")
    table = os.getenv("AUDIT_PG_TABLE", "audit_task_execution")

    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute(
                    f"""
                    SELECT MAX(end_date)
                    FROM {schema}.{table}
                    WHERE state = 'success'
                      AND extra_json->>'airbyte_connection_id' = %s
                    """,
                    (connection_id,),
                )
                row = cur.fetchone()
                if not row or not row[0]:
                    return None
                last_end: datetime = row[0]
                # Đảm bảo timezone-aware
                if last_end.tzinfo is None:
                    last_end = last_end.replace(tzinfo=timezone.utc)
                return last_end
    finally:
        conn.close()


def _get_policy_from_db(
    connection_id: str,
) -> Optional[AirbyteSyncPolicyConfig]:
    """
    Lấy policy từ bảng airbyte_sync_policy (nếu tồn tại).

    Returns:
        AirbyteSyncPolicyConfig (nguồn 'db') hoặc None nếu không có row.
    """
    conn = _get_audit_pg_conn()
    schema = os.getenv("AIRBYTE_SYNC_POLICY_SCHEMA", "public")
    table = os.getenv("AIRBYTE_SYNC_POLICY_TABLE", "airbyte_sync_policy")

    try:
        with conn:
            with conn.cursor() as cur:
                try:
                    cur.execute(
                        f"""
                        SELECT
                            min_success_interval_hours,
                            skip_sync
                        FROM {schema}.{table}
                        WHERE connection_id = %s
                        """,
                        (connection_id,),
                    )
                    row = cur.fetchone()
                    if not row:
                        return None
                    hours, skip_sync = row
                except Exception:
                    # Backward-compatible: bảng chưa có cột mới, thử đọc cột cũ
                    try:
                        cur.execute(
                            f"""
                            SELECT min_success_interval_minutes, skip_sync
                            FROM {schema}.{table}
                            WHERE connection_id = %s
                            """,
                            (connection_id,),
                        )
                        row = cur.fetchone()
                        if not row:
                            return None
                        minutes, skip_sync = row
                        # Chuyển đổi phút sang giờ
                        hours = float(minutes) / 60.0 if minutes is not None else None
                    except Exception:
                        return None

                try:
                    hours_float = float(hours) if hours is not None else None
                except (TypeError, ValueError):
                    hours_float = None

                return AirbyteSyncPolicyConfig(
                    min_success_interval_hours=hours_float,
                    skip_sync=bool(skip_sync),
                    source="db",
                )
    except Exception:
        # Nếu bảng chưa tồn tại hoặc lỗi gì đó, coi như không có policy
        return None
    finally:
        conn.close()


def wait_for_airbyte_job_completion(
    *,
    connection_id: str,
    airbyte_conn_id: str = "airbyte_connection",
    max_wait_minutes: Optional[float] = None,
    poll_interval_seconds: Optional[float] = None,
) -> bool:
    """
    Đợi job Airbyte hiện tại (nếu có) hoàn thành trước khi quyết định trigger sync mới.

    Returns:
        True  - Nếu không có job nào đang chạy, hoặc job hiện tại kết thúc với trạng thái "succeeded".
        False - Nếu job kết thúc với trạng thái lỗi / bị hủy, hoặc vượt quá max_wait_minutes.
    """
    logger = logging.getLogger(__name__)

    # Giá trị mặc định có thể override bằng env
    if max_wait_minutes is None:
        try:
            max_wait_minutes = float(os.getenv("AIRBYTE_RUNNING_MAX_WAIT_MINUTES", "30"))
        except ValueError:
            max_wait_minutes = 30.0

    if poll_interval_seconds is None:
        try:
            poll_interval_seconds = float(
                os.getenv("AIRBYTE_RUNNING_POLL_INTERVAL_SECONDS", "15")
            )
        except ValueError:
            poll_interval_seconds = 30.0

    deadline = datetime.now(timezone.utc) + timedelta(minutes=max_wait_minutes)

    while True:
        last_job = _fetch_latest_airbyte_job(
            connection_id=connection_id,
            airbyte_conn_id=airbyte_conn_id,
        )
        if not last_job:
            # Không có job nào -> không cần đợi
            logger.info(
                "Không tìm thấy job Airbyte nào cho connection_id=%s khi đang chờ, tiếp tục.",
                connection_id,
            )
            return True

        status = (last_job.get("status") or "").lower()
        job_id = last_job.get("id")

        if status in ACTIVE_JOB_STATUSES:
            now_utc = datetime.now(timezone.utc)
            if now_utc >= deadline:
                logger.warning(
                    "Đợi job Airbyte (id=%s, connection_id=%s) vượt quá giới hạn %s phút, coi như timeout.",
                    job_id,
                    connection_id,
                    max_wait_minutes,
                )
                return False

            logger.info(
                "Job Airbyte hiện đang chạy (id=%s, connection_id=%s, status=%s). "
                "Sẽ kiểm tra lại sau %s giây.",
                job_id,
                connection_id,
                status,
                poll_interval_seconds,
            )
            time.sleep(poll_interval_seconds)
            continue

        # Job đã kết thúc
        if status == "succeeded":
            logger.info(
                "Job Airbyte đã hoàn thành thành công (id=%s, connection_id=%s).",
                job_id,
                connection_id,
            )
            time.sleep(10) # wait 10 seconds to avoid race condition
            return True

        logger.warning(
            "Job Airbyte kết thúc với trạng thái không thành công (id=%s, connection_id=%s, status=%s).",
            job_id,
            connection_id,
            status,
        )
        return False


def should_run_airbyte_sync(
    *,
    dag_id: str,
    task_id: str,
    connection_id: str,
    min_success_interval_minutes: int,
    connection_name: Optional[str] = None,
    stream_name: Optional[str] = None,
    airbyte_conn_id: str = "airbyte_connection",
) -> bool:
    """
    Policy tổng hợp:
    1. Nếu connection đang có job "running/pending/incomplete":
       - Đợi job hiện tại hoàn thành (tối đa AIRBYTE_RUNNING_MAX_WAIT_MINUTES).
       - Nếu job thành công -> tiếp tục đánh giá policy (min interval).
       - Nếu job thất bại/timeout -> không chạy (return False).
    2. Nếu skip_sync = True trong DB -> không chạy (return False).
    3. Nếu không có job đang chạy và không skip:
       - Nếu có policy trong bảng airbyte_sync_policy:
           * Dùng min_success_interval_hours trong DB (chuyển sang phút) thay vì tham số mặc định.
       - Nếu chưa có bản ghi success nào trong audit -> chạy (True).
       - Nếu có, và lần success gần nhất cách hiện tại < min_success_interval -> không chạy (False).
       - Ngược lại -> chạy (True).

    Tham số min_success_interval_minutes:
      - Được dùng như giá trị mặc định (fallback) khi DB chưa có policy cho connection đó.
      - Đơn vị: phút (để tương thích với code cũ).
    """
    # 1. DB policy (nếu có)
    db_policy = _get_policy_from_db(connection_id)

    # 2. Hard stop rule: skip_sync (ưu tiên cao nhất)
    if db_policy and db_policy.skip_sync:
        return False

    # 3. Nếu đang chạy -> đợi job hiện tại hoàn thành trước khi quyết định
    try:
        if is_airbyte_connection_running(
            connection_id=connection_id,
            airbyte_conn_id=airbyte_conn_id,
        ):
            try:
                is_job_completed = wait_for_airbyte_job_completion(
                    connection_id=connection_id,
                    airbyte_conn_id=airbyte_conn_id,
                )
            except Exception:
                # Nếu việc đợi job gặp lỗi bất ngờ, không muốn chặn pipeline -> cho phép chạy
                return True
            """
            wait_for_airbyte_job_completion --> True sau khi đợi Job hoàn thành thành công
            """
            if not is_job_completed: # nếu job không hoàn thành thành công, should_run_airbyte_sync --> True
                return True
    except Exception:
        # Nếu check API lỗi, không muốn chặn pipeline -> cho phép chạy
        return True

    # 4. Xác định min interval từ DB (nếu có) hoặc dùng default (phút)
    # Chuyển đổi giờ sang phút để so sánh
    if db_policy and db_policy.min_success_interval_hours is not None:
        effective_min_interval_minutes = float(db_policy.min_success_interval_hours) * 60.0
    else:
        effective_min_interval_minutes = float(min_success_interval_minutes)

    # 5. Kiểm tra khoảng thời gian từ lần success gần nhất
    last_success_end = _get_last_success_end_time(connection_id=connection_id)
    if last_success_end is None:
        return True

    now_utc = datetime.now(timezone.utc)
    diff_minutes = (now_utc - last_success_end).total_seconds() / 60.0

    return diff_minutes >= effective_min_interval_minutes

