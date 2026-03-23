from __future__ import annotations

from datetime import datetime

from . import db


class DashboardConfig(db.Model):
    """
    Bảng cấu hình chính cho mỗi dashboard / DAG pipeline.

    Ví dụ:
        code = "quality_control"
        dag_id = "flow_quality_control"
    """

    __tablename__ = "dashboard_config"

    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(100), unique=True, nullable=False)
    name = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text)

    dag_id = db.Column(db.String(255), nullable=False)
    schedule_interval = db.Column(db.String(255), nullable=False)

    # dbt target profile cho dashboard này: 'dev' hoặc 'prod'
    dbt_target = db.Column(db.String(20), nullable=False, default="prod")

    powerbi_workspace_id = db.Column(db.String(255))
    powerbi_dataset_id = db.Column(db.String(255))

    # Cách lấy config dbt models cho dashboard này:
    # - "manual": dùng danh sách lưu trong bảng dashboard_dbt_models.
    # - "auto": suy ra từ dbt manifest (tags/meta) dựa trên code (dashboard_code).
    dbt_mode = db.Column(db.String(20), nullable=False, default="manual")

    # Cách lấy danh sách Airbyte connections cho dashboard:
    # - "manual": dùng bảng dashboard_airbyte_connections.
    # - "auto": suy ra từ dbt manifest + meta.airbyte_connection_key trong source.yml.
    # - "mixed": union auto ∪ manual.
    airbyte_mode = db.Column(db.String(20), nullable=False, default="manual")

    is_active = db.Column(db.Boolean, nullable=False, default=True)

    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )


class AirbyteSyncPolicy(db.Model):
    """
    Bảng cấu hình policy sync cho từng Airbyte connection.

    - connection_id: UUID Airbyte connection.
    - connection_name: tên hiển thị (tham khảo, không bắt buộc).
    - min_success_interval_hours: khoảng thời gian tối thiểu (giờ)
      giữa 2 lần sync thành công liên tiếp (0 = không giới hạn).
      Ví dụ: 30 phút = 0.5 giờ, 2 giờ = 2.0
    - skip_sync: luôn skip sync (ưu tiên cao nhất)
    """

    __tablename__ = "airbyte_sync_policy"

    id = db.Column(db.Integer, primary_key=True)

    connection_id = db.Column(db.String(255), unique=True, nullable=False)
    connection_name = db.Column(db.String(255))

    min_success_interval_hours = db.Column(db.Float, nullable=False, default=0.0)
    skip_sync = db.Column(db.Boolean, nullable=False, default=False)

    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )


class DashboardAirbyteConnection(db.Model):
    """
    Danh sách các Airbyte connections gắn với từng dashboard.

    - key: "business key" dùng trong DAG code, ví dụ: "qc_bag_header_and_history".
    - connection_id: UUID của Airbyte connection (từ Airbyte).
    """

    __tablename__ = "dashboard_airbyte_connections"

    id = db.Column(db.Integer, primary_key=True)

    dashboard_id = db.Column(
        db.Integer,
        db.ForeignKey("dashboard_config.id", ondelete="CASCADE"),
        nullable=False,
    )
    key = db.Column(db.String(100), nullable=False)
    connection_id = db.Column(db.String(255), nullable=False)
    connection_name = db.Column(db.String(255))

    dashboard = db.relationship(
        "DashboardConfig",
        backref=db.backref(
            "airbyte_connections",
            cascade="all, delete-orphan",
        ),
    )


class DashboardDbtModel(db.Model):
    """
    Danh sách các dbt models sẽ được run cho từng dashboard, có thứ tự.
    """

    __tablename__ = "dashboard_dbt_models"

    id = db.Column(db.Integer, primary_key=True)

    dashboard_id = db.Column(
        db.Integer,
        db.ForeignKey("dashboard_config.id", ondelete="CASCADE"),
        nullable=False,
    )
    model_name = db.Column(db.String(255), nullable=False)
    order_index = db.Column(db.Integer, nullable=False, default=0)

    dashboard = db.relationship(
        "DashboardConfig",
        backref=db.backref(
            "dbt_models",
            cascade="all, delete-orphan",
            order_by="DashboardDbtModel.order_index",
        ),
    )


class PipelineConfig(db.Model):
    """
    Consolidated pipeline: gom nhiều dashboard config vào chung một DAG.

    Luồng thực thi:
      Start → Airbyte sync (union connections, batch_size song song)
      → dbt run (union models, pool="dbt_pool")
      → Selective Power BI refresh per dashboard (chỉ refresh nếu đủ interval)
      → End
    """

    __tablename__ = "pipeline_config"

    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(100), unique=True, nullable=False)
    name = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text)

    dag_id = db.Column(db.String(255), nullable=False)
    schedule_interval = db.Column(db.String(255), nullable=False)
    batch_size = db.Column(db.Integer, nullable=False, default=5)

    is_active = db.Column(db.Boolean, nullable=False, default=True)

    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )


class PipelineDashboardMember(db.Model):
    """
    Liên kết N-N giữa pipeline và dashboard.

    Mỗi member có refresh_interval_minutes riêng: sau dbt run xong,
    chỉ trigger Power BI refresh nếu đã qua đủ thời gian kể từ lần
    refresh thành công gần nhất.

    Ví dụ:
      - dash_tien_do_san_xuat: 60 phút (1 tiếng / lần)
      - dash_leadtime:         120 phút (2 tiếng / lần)
      - dash_ty_le_dap_ung:    15 phút
    """

    __tablename__ = "pipeline_dashboard_members"

    id = db.Column(db.Integer, primary_key=True)

    pipeline_id = db.Column(
        db.Integer,
        db.ForeignKey("pipeline_config.id", ondelete="CASCADE"),
        nullable=False,
    )
    dashboard_id = db.Column(
        db.Integer,
        db.ForeignKey("dashboard_config.id", ondelete="CASCADE"),
        nullable=False,
    )
    refresh_interval_minutes = db.Column(db.Integer, nullable=False, default=60)

    pipeline = db.relationship(
        "PipelineConfig",
        backref=db.backref(
            "members",
            cascade="all, delete-orphan",
            order_by="PipelineDashboardMember.id",
        ),
    )
    dashboard = db.relationship("DashboardConfig")


# ---------------------------------------------------------------------------
# Data Quality Hub models
# ---------------------------------------------------------------------------

class DQCheckDefinition(db.Model):
    """
    Định nghĩa một check trong Data Quality Hub.

    check_type:
      - freshness      : kiểm tra dữ liệu có mới không
      - dbt_test       : chạy dbt test --select ...
      - reconciliation : so sánh source (cdc.*) vs target (mart)
      - elementary     : chạy elementary report
      - gx             : Great Expectations checkpoint (phase sau)
    """

    __tablename__ = "dq_check_definition"

    id = db.Column(db.Integer, primary_key=True)
    dashboard_code = db.Column(db.String(100), nullable=False, index=True)
    check_name = db.Column(db.String(255), nullable=False)
    check_type = db.Column(db.String(50), nullable=False, default="reconciliation")
    severity = db.Column(db.String(20), nullable=False, default="high")
    owner = db.Column(db.String(100))
    description = db.Column(db.Text)

    source_table = db.Column(db.String(255))
    target_model = db.Column(db.String(255))
    grain = db.Column(db.String(255))

    sql_file_path = db.Column(db.String(500))
    spec_md_path = db.Column(db.String(500))

    config_json = db.Column(db.JSON)

    is_active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    __table_args__ = (
        db.UniqueConstraint("dashboard_code", "check_name", name="uq_dq_check_dash_name"),
    )


class DQRunBatch(db.Model):
    """
    Một lần chạy batch (có thể gồm nhiều checks cùng dashboard).
    """

    __tablename__ = "dq_run_batch"

    id = db.Column(db.Integer, primary_key=True)
    dashboard_code = db.Column(db.String(100), nullable=False, index=True)
    triggered_by = db.Column(db.String(50), nullable=False, default="manual_ui")
    triggered_by_user = db.Column(db.String(100))
    status = db.Column(db.String(20), nullable=False, default="running")
    started_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    ended_at = db.Column(db.DateTime)


class DQRunResult(db.Model):
    """
    Kết quả chạy từng check trong một run batch.
    Normalize chung cho mọi check_type (dbt_test, reconciliation, gx, ...).
    """

    __tablename__ = "dq_run_result"

    id = db.Column(db.Integer, primary_key=True)
    run_batch_id = db.Column(
        db.Integer,
        db.ForeignKey("dq_run_batch.id", ondelete="CASCADE"),
        nullable=False,
    )
    check_definition_id = db.Column(
        db.Integer,
        db.ForeignKey("dq_check_definition.id", ondelete="SET NULL"),
        nullable=True,
    )

    check_name = db.Column(db.String(255))
    check_type = db.Column(db.String(50))
    severity = db.Column(db.String(20))
    status = db.Column(db.String(20), nullable=False, default="running")

    source_count = db.Column(db.Integer)
    target_count = db.Column(db.Integer)
    mismatch_count = db.Column(db.Integer)
    mismatch_pct = db.Column(db.Float)

    duration_ms = db.Column(db.Integer)
    error_message = db.Column(db.Text)
    summary_json = db.Column(db.JSON)
    sample_rows_json = db.Column(db.JSON)

    executed_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    run_batch = db.relationship(
        "DQRunBatch",
        backref=db.backref("results", cascade="all, delete-orphan", order_by="DQRunResult.id"),
    )
    check_definition = db.relationship("DQCheckDefinition")


