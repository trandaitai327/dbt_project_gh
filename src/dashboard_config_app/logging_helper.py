"""
Helper để lưu và truy xuất logs cho Dashboard Config App.

Lưu logs vào memory buffer (có thể mở rộng lưu vào DB/file sau).
"""

from __future__ import annotations

import logging
from collections import deque
from datetime import datetime
from typing import Deque, Dict, List, Optional

# In-memory buffer lưu logs (giới hạn 1000 entries để tránh memory leak)
_log_buffer: Deque[Dict[str, any]] = deque(maxlen=1000)


class DashboardConfigLogger:
    """
    Custom logger cho Dashboard Config App.
    Lưu logs vào memory buffer để có thể xem qua UI.
    """

    def __init__(self, name: str = "dashboard_config_app"):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.DEBUG)

    def _add_to_buffer(
        self,
        level: str,
        message: str,
        dashboard_code: Optional[str] = None,
        section: Optional[str] = None,
        extra_data: Optional[Dict] = None,
    ):
        """Thêm log entry vào buffer."""
        entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": level,
            "message": message,
            "dashboard_code": dashboard_code,
            "section": section,
            "extra": extra_data or {},
        }
        _log_buffer.append(entry)

        # Đồng thời log vào Python logging (để xem trong console/file nếu cần)
        log_method = getattr(self.logger, level.lower(), self.logger.info)
        log_msg = f"[{dashboard_code or 'N/A'}] [{section or 'N/A'}] {message}"
        if extra_data:
            log_msg += f" | Extra: {extra_data}"
        log_method(log_msg)

    def debug(
        self,
        message: str,
        dashboard_code: Optional[str] = None,
        section: Optional[str] = None,
        **kwargs,
    ):
        self._add_to_buffer("DEBUG", message, dashboard_code, section, kwargs)

    def info(
        self,
        message: str,
        dashboard_code: Optional[str] = None,
        section: Optional[str] = None,
        **kwargs,
    ):
        self._add_to_buffer("INFO", message, dashboard_code, section, kwargs)

    def warning(
        self,
        message: str,
        dashboard_code: Optional[str] = None,
        section: Optional[str] = None,
        **kwargs,
    ):
        self._add_to_buffer("WARNING", message, dashboard_code, section, kwargs)

    def error(
        self,
        message: str,
        dashboard_code: Optional[str] = None,
        section: Optional[str] = None,
        exc_info: Optional[Exception] = None,
        **kwargs,
    ):
        extra = kwargs.copy()
        if exc_info:
            extra["exception"] = str(exc_info)
            extra["exception_type"] = type(exc_info).__name__
        self._add_to_buffer("ERROR", message, dashboard_code, section, extra)


# Global logger instance
app_logger = DashboardConfigLogger()


def get_logs(
    dashboard_code: Optional[str] = None,
    level: Optional[str] = None,
    section: Optional[str] = None,
    limit: int = 100,
) -> List[Dict[str, any]]:
    """
    Lấy logs từ buffer với filter.

    Args:
        dashboard_code: Lọc theo dashboard code.
        level: Lọc theo level (DEBUG, INFO, WARNING, ERROR).
        section: Lọc theo section (basic, airbyte, dbt).
        limit: Giới hạn số lượng entries trả về.

    Returns:
        List các log entries (mới nhất trước).
    """
    logs = list(_log_buffer)

    # Filter
    if dashboard_code:
        logs = [log for log in logs if log.get("dashboard_code") == dashboard_code]
    if level:
        logs = [log for log in logs if log.get("level") == level.upper()]
    if section:
        logs = [log for log in logs if log.get("section") == section]

    # Sort theo timestamp (mới nhất trước)
    logs.sort(key=lambda x: x.get("timestamp", ""), reverse=True)

    return logs[:limit]


def clear_logs():
    """Xoá toàn bộ logs trong buffer (dùng cho testing hoặc reset)."""
    global _log_buffer
    _log_buffer.clear()
