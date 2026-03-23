from __future__ import annotations

import os
import sys
from pathlib import Path

# Đảm bảo src/ nằm trên sys.path để sibling package `config` luôn resolve được,
# bất kể Flask được gọi từ thư mục nào hoặc với FLASK_APP dạng src.dashboard_config_app.
_SRC_ROOT = str(Path(__file__).resolve().parents[1])
if _SRC_ROOT not in sys.path:
    sys.path.insert(0, _SRC_ROOT)

from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text

# Global SQLAlchemy instance (được dùng chung trong toàn app)
db = SQLAlchemy()


def _build_default_db_uri() -> str:
    """
    Xây dựng default SQLAlchemy URI để trỏ tới Postgres DWH hiện tại.

    Ưu tiên các biến môi trường DASHBOARD_CONFIG_PG_*
    Nếu không có sẽ fallback sang POWER_SERVICE_PG_* (đã dùng trong export_powerbi_datasets)
    hoặc giá trị mặc định đang dùng trong các script.
    """
    user = os.getenv("DASHBOARD_CONFIG_PG_USER", os.getenv("POWER_SERVICE_PG_USER", "postgres"))
    password = os.getenv(
        "DASHBOARD_CONFIG_PG_PASSWORD",
        os.getenv("POWER_SERVICE_PG_PASSWORD", "postgres"),
    )
    host = os.getenv(
        "DASHBOARD_CONFIG_PG_HOST",
        os.getenv("POWER_SERVICE_PG_HOST", "172.17.90.120"),
    )
    port = os.getenv(
        "DASHBOARD_CONFIG_PG_PORT",
        os.getenv("POWER_SERVICE_PG_PORT", "5432"),
    )
    db = os.getenv("DASHBOARD_CONFIG_PG_DB", os.getenv("POWER_SERVICE_PG_DB", "postgres"))

    return f"postgresql+psycopg2://{user}:{password}@{host}:{port}/{db}"


def create_app() -> Flask:
    """
    Flask application factory cho Dashboard Config UI.

    Chạy app (ví dụ):
        export FLASK_APP=dashboard_config_app:create_app
        flask run --host=0.0.0.0 --port=5000
    """
    app = Flask(__name__)

    # Basic config
    app.config["SECRET_KEY"] = os.getenv(
        "DASHBOARD_CONFIG_SECRET_KEY",
        "please-change-me",
    )
    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv(
        "DASHBOARD_CONFIG_SQLALCHEMY_DATABASE_URI",
        _build_default_db_uri(),
    )
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    # Init extensions
    db.init_app(app)

    # Đăng ký blueprint
    from .routes import bp as main_bp
    from .routes_data_quality import dq_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(dq_bp)

    # Tự động tạo bảng nếu chưa có
    with app.app_context():
        from . import models  # noqa: F401  # đảm bảo models được import

        db.create_all()
        # Best-effort: bổ sung columns mới (không dùng alembic)
        _ensure_airbyte_sync_policy_columns()
        _ensure_dashboard_config_columns()
        _ensure_pipeline_tables()

    return app


def _ensure_airbyte_sync_policy_columns() -> None:
    """
    Đảm bảo bảng airbyte_sync_policy có các cột mới (idempotent).
    Chỉ đảm bảo skip_sync tồn tại (các cột khác đã bỏ).
    """
    stmts = [
        "ALTER TABLE IF EXISTS airbyte_sync_policy ADD COLUMN IF NOT EXISTS skip_sync BOOLEAN NOT NULL DEFAULT FALSE",
        # Fallback nếu bảng nằm trong schema dbo (tuỳ search_path)
        "ALTER TABLE IF EXISTS dbo.airbyte_sync_policy ADD COLUMN IF NOT EXISTS skip_sync BOOLEAN NOT NULL DEFAULT FALSE",
    ]
    try:
        for s in stmts:
            db.session.execute(text(s))
        db.session.commit()
    except Exception:
        db.session.rollback()


def _ensure_dashboard_config_columns() -> None:
    """
    Đảm bảo bảng dashboard_config có các cột mới (ví dụ: dbt_target).
    """
    stmts = [
        "ALTER TABLE IF NOT EXISTS dashboard_config ADD COLUMN IF NOT EXISTS dbt_target VARCHAR(20) NOT NULL DEFAULT 'prod'",
        # Fallback nếu bảng nằm trong schema dbo
        "ALTER TABLE IF NOT EXISTS dbo.dashboard_config ADD COLUMN IF NOT EXISTS dbt_target VARCHAR(20) NOT NULL DEFAULT 'prod'",
    ]
    try:
        for s in stmts:
            db.session.execute(text(s))
        db.session.commit()
    except Exception:
        db.session.rollback()


def _ensure_pipeline_tables() -> None:
    """
    Đảm bảo bảng pipeline_config và pipeline_dashboard_members tồn tại.
    db.create_all() đã tạo; hàm này chỉ bổ sung cột nếu schema thay đổi sau này.
    """
    stmts = [
        "ALTER TABLE IF EXISTS pipeline_config ADD COLUMN IF NOT EXISTS batch_size INTEGER NOT NULL DEFAULT 5",
    ]
    try:
        for s in stmts:
            db.session.execute(text(s))
        db.session.commit()
    except Exception:
        db.session.rollback()

