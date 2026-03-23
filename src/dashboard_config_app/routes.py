from __future__ import annotations

from typing import List, Dict, Any, Optional
from datetime import datetime
import importlib
import os
import subprocess

from flask import (
    Blueprint,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from functools import wraps
from sqlalchemy import text

from . import db
from .models import (
    DashboardConfig,
    DashboardAirbyteConnection,
    DashboardDbtModel,
    AirbyteSyncPolicy,
    PipelineConfig,
    PipelineDashboardMember,
)
from .logging_helper import app_logger, get_logs
from .dbt_schema_helper import (
    get_all_models_with_dashboards,
    get_all_models_from_schema,
    update_multiple_models_dashboards,
    update_model_dashboard,
)
from ..jobs.dbt_dependency_helper import (
    get_dbt_models_and_airbyte_keys_for_dashboard,
)

# Đảm bảo có thể import được airbyte_common giống như trong Airflow
import sys
from pathlib import Path

_BASE_DIR = Path(__file__).resolve().parents[1]  # trỏ tới thư mục src/
_DAGS_DIR = _BASE_DIR / "dags"
_DAGS_PATH = str(_DAGS_DIR)
if _DAGS_PATH not in sys.path:
    # insert(0): ưu tiên src/dags, tránh trùng tên module trên sys.path
    sys.path.insert(0, _DAGS_PATH)


def _airbyte_common_runtime():
    """
    Luôn đọc lại ``dags/airbyte_common.py`` từ disk.

    Flask (và ``from airbyte_common import ...`` một lần lúc start) giữ bản
    ``AIRBYTE_CONNECTIONS`` cũ trong ``sys.modules``. Sau khi regenerate file
    hoặc thêm key mới (vd: ``mssql__hr_org``), process chưa restart sẽ vẫn
    KeyError / thiếu ``connection_id`` khi auto-fill.
    """
    import airbyte_common

    return importlib.reload(airbyte_common)


bp = Blueprint("dashboard_config_app", __name__)


def _run_dbt_compile(section: str = "manage_dbt_models") -> None:
    """
    Chạy `dbt compile` sau khi cập nhật schema.yml / meta.dashboard.

    Best-effort: luôn cố gắng chạy, log stdout/stderr vào app_logger.
    Lỗi compile sẽ được hiển thị dưới dạng flash message nhưng
    KHÔNG rollback các thay đổi schema.yml đã lưu trước đó.
    """
    dbt_project_dir = _BASE_DIR.parent / "dbt_project"
    profiles_dir = dbt_project_dir / "profiles"

    cmd = [
        "dbt",
        "compile",
        "--project-dir",
        str(dbt_project_dir),
    ]
    if profiles_dir.is_dir():
        cmd.extend(["--profiles-dir", str(profiles_dir)])

    app_logger.info(
        "Bắt đầu chạy dbt compile sau khi cập nhật schema.yml",
        section=section,
        command=" ".join(cmd),
        project_dir=str(dbt_project_dir),
        profiles_dir=str(profiles_dir),
    )

    try:
        result = subprocess.run(
            cmd,
            check=True,
            capture_output=True,
            text=True,
        )
        stdout_tail = (result.stdout or "")[-4000:]
        stderr_tail = (result.stderr or "")[-4000:]

        app_logger.info(
            "dbt compile hoàn thành thành công.",
            section=section,
            stdout=stdout_tail,
            stderr=stderr_tail,
        )
        flash("Đã chạy dbt compile sau khi cập nhật schema.yml.", "success")
    except subprocess.CalledProcessError as exc:
        app_logger.error(
            f"dbt compile thất bại: returncode={exc.returncode}",
            section=section,
            stdout=(exc.stdout or "")[-4000:],
            stderr=(exc.stderr or "")[-4000:],
            exc_info=exc,
        )
        flash(
            "Lỗi khi chạy dbt compile. Vui lòng kiểm tra logs để biết chi tiết.",
            "danger",
        )
    except Exception as exc:  # pragma: no cover
        app_logger.error(
            f"Lỗi bất ngờ khi chạy dbt compile: {type(exc).__name__}: {exc}",
            section=section,
            exc_info=exc,
        )
        flash(
            "Lỗi bất ngờ khi chạy dbt compile. Vui lòng kiểm tra logs để biết chi tiết.",
            "danger",
        )


AUTH_USERNAME = os.environ.get("DASHBOARD_AUTH_USERNAME", "sevago@sip.com.vn")
AUTH_PASSWORD = os.environ.get("DASHBOARD_AUTH_PASSWORD", "sevago")


def login_required(f):
    """
    Decorator để yêu cầu đăng nhập trước khi truy cập route.
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get("logged_in"):
            flash("Vui lòng đăng nhập để tiếp tục.", "warning")
            return redirect(url_for("dashboard_config_app.login", next=request.url))
        return f(*args, **kwargs)
    return decorated_function


@bp.route("/login", methods=["GET", "POST"])
def login():
    """
    Màn hình đăng nhập.
    """
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()
        
        if username == AUTH_USERNAME and password == AUTH_PASSWORD:
            session["logged_in"] = True
            session["username"] = username
            flash("Đăng nhập thành công!", "success")
            next_url = request.args.get("next") or url_for("dashboard_config_app.list_dashboards")
            return redirect(next_url)
        else:
            flash("Tên đăng nhập hoặc mật khẩu không đúng.", "danger")
    
    # Nếu đã đăng nhập, redirect về trang chủ
    if session.get("logged_in"):
        return redirect(url_for("dashboard_config_app.list_dashboards"))
    
    return render_template("login.html")


@bp.route("/logout")
def logout():
    """
    Đăng xuất.
    """
    session.clear()
    flash("Đã đăng xuất thành công.", "info")
    return redirect(url_for("dashboard_config_app.login"))


def _fetch_airbyte_connections() -> List[Dict[str, Any]]:
    """
    Lấy danh sách Airbyte connections từ bảng dbo.airbyte_connections (nếu có).
    Dùng để hiển thị tham khảo cho người dùng dễ copy connection_id.
    """
    sql = text(
        """
        SELECT
            connection_id,
            name,
            status,
            source_name,
            destination_name
        FROM dbo.airbyte_connections
        ORDER BY name
        """
    )
    try:
        rows = db.session.execute(sql).mappings().all()
    except Exception:  # pragma: no cover - bảng có thể chưa tồn tại
        return []
    return list(rows)


def _list_python_config_files() -> List[str]:
    """
    Liệt kê các file *_config.py trong thư mục src/config.
    Trả về danh sách tên file (chỉ basename).
    """
    config_dir = _BASE_DIR / "config"
    if not config_dir.is_dir():
        return []
    files: List[str] = []
    for path in sorted(config_dir.glob("*_config.py")):
        # Bỏ qua base / store config
        if path.name in {"base_request_config.py", "dashboard_config_store.py"}:
            continue
        files.append(path.name)
    return files


def _import_dashboard_config_file(
    dashboard: DashboardConfig,
    filename: str,
) -> None:
    """
    Import 1 file *_config.py và sync config vào DB cho dashboard hiện tại.

    - POWER_BI_WORKSPACE_ID / POWER_BI_DATASET_ID -> dashboard.powerbi_*
    - AIRBYTE_CONNECTION_KEYS_<CODE> -> DashboardAirbyteConnection
    - DBT_MODELS_<CODE> -> DashboardDbtModel
    """
    config_dir = _BASE_DIR / "config"
    target_path = config_dir / filename
    if not target_path.is_file():
        raise FileNotFoundError(f"Không tìm thấy file config: {target_path}")

    # Dùng dashboard.code để xác định hậu tố constant, ví dụ:
    # code = "tien_do_san_xuat" -> *_TIEN_DO_SAN_XUAT
    code = (dashboard.code or "").strip()
    if not code:
        raise ValueError("Dashboard code không được rỗng khi import config.")
    code_upper = code.upper()

    # Dynamic import module từ file
    import importlib.util

    spec = importlib.util.spec_from_file_location(
        f"dashboard_config_app.imported.{code}",
        target_path,
    )
    if spec is None or spec.loader is None:
        raise ImportError(f"Không thể load module từ file: {target_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)  # type: ignore[arg-type]

    # 1. Power BI
    workspace_id = getattr(module, "POWER_BI_WORKSPACE_ID", None)
    dataset_id = getattr(module, "POWER_BI_DATASET_ID", None)
    if workspace_id:
        dashboard.powerbi_workspace_id = str(workspace_id)
    if dataset_id:
        dashboard.powerbi_dataset_id = str(dataset_id)

    # 2. Airbyte connection keys
    airbyte_attr = f"AIRBYTE_CONNECTION_KEYS_{code_upper}"
    airbyte_keys = getattr(module, airbyte_attr, None)
    if isinstance(airbyte_keys, (list, tuple)):
        DashboardAirbyteConnection.query.filter_by(
            dashboard_id=dashboard.id
        ).delete()
        for key in airbyte_keys:
            key_str = str(key).strip()
            if not key_str:
                continue
            # Chỉ lưu key, connection_id sẽ được auto map từ airbyte_common khi lưu basic
            db.session.add(
                DashboardAirbyteConnection(
                    dashboard_id=dashboard.id,
                    key=key_str,
                    connection_id="",
                    connection_name=None,
                )
            )

    # 3. dbt models
    dbt_attr = f"DBT_MODELS_{code_upper}"
    dbt_models = getattr(module, dbt_attr, None)
    if isinstance(dbt_models, (list, tuple)):
        DashboardDbtModel.query.filter_by(dashboard_id=dashboard.id).delete()
        for idx, model in enumerate(dbt_models):
            model_name = str(model).strip()
            if not model_name:
                continue
            db.session.add(
                DashboardDbtModel(
                    dashboard_id=dashboard.id,
                    model_name=model_name,
                    order_index=idx,
                )
            )



def _generate_dashboard_config_file(dashboard: DashboardConfig) -> Path:
    """
    Generate file config Python cho dashboard, ví dụ:
    src/config/quality_control_config.py
    """
    code = (dashboard.code or "").strip()
    if not code:
        raise ValueError("Dashboard code không được rỗng khi generate config file.")

    # Chuẩn hoá để dùng trong tên constant (QUALITY_CONTROL)
    code_upper = code.upper()

    # Lấy danh sách Airbyte keys & dbt models từ DB (giữ nguyên thứ tự order_index)
    airbyte_keys = [rel.key for rel in dashboard.airbyte_connections]
    dbt_models = [m.model_name for m in dashboard.dbt_models]

    # Đường dẫn file config đích (src/config/<code>_config.py)
    config_dir = _BASE_DIR / "config"
    config_dir.mkdir(parents=True, exist_ok=True)
    target_path = config_dir / f"{code}_config.py"

    lines: List[str] = []

    # Docstring
    lines.append('"""')
    lines.append(f'Config/domain cho {dashboard.name} dashboard.')
    lines.append("")
    lines.append("Mục tiêu:")
    lines.append("- Gom các thông tin cấu hình liên quan đến domain này:")
    lines.append("  + Power BI workspace / dataset.")
    lines.append("  + Danh sách dbt models.")
    lines.append("  + Các Airbyte connection keys dùng trong domain này.")
    lines.append('"""')
    lines.append("")
    lines.append("from typing import List")
    lines.append("")
    lines.append("")
    # Power BI
    lines.append("# =========================")
    lines.append("# Power BI configuration")
    lines.append("# =========================")
    lines.append("")
    workspace_id = dashboard.powerbi_workspace_id or ""
    dataset_id = dashboard.powerbi_dataset_id or ""
    lines.append(
        f'POWER_BI_WORKSPACE_ID: str = "{workspace_id}"'
    )
    lines.append(
        f'POWER_BI_DATASET_ID: str = "{dataset_id}"'
    )
    lines.append("")
    lines.append("")
    # Airbyte
    lines.append("# =========================")
    lines.append("# Airbyte configuration")
    lines.append("# =========================")
    lines.append("")
    lines.append(
        f"AIRBYTE_CONNECTION_KEYS_{code_upper}: List[str] = ["
    )
    if airbyte_keys:
        for key in airbyte_keys:
            lines.append(f'    "{key}",')
    lines.append("]")
    lines.append("")
    lines.append("")
    # dbt
    lines.append("# =========================")
    lines.append("# dbt configuration")
    lines.append("# =========================")
    lines.append("")
    # dbt target cho dashboard này
    dbt_target = getattr(dashboard, "dbt_target", None) or "prod"
    lines.append(f'DBT_TARGET_{code_upper}: str = "{dbt_target}"')
    lines.append("")

    lines.append(
        f"DBT_MODELS_{code_upper}: List[str] = ["
    )
    if dbt_models:
        for model in dbt_models:
            lines.append(f'    "{model}",')
    lines.append("]")
    lines.append("")

    content = "\n".join(lines) + "\n"
    target_path.write_text(content, encoding="utf-8")

    return target_path


def _generate_airbyte_common_file() -> Path:
    """
    Generate (overwrite) file dags/airbyte_common.py từ bảng dbo.airbyte_ingestion_tables.

    - Key trong AIRBYTE_CONNECTIONS sẽ là airbyte_connection_key (tương ứng connection_name).
    - Value là AirbyteConnection(id=<connection_id>, ui_name=<connection_name>, description=None).
    """
    import json

    sql = text(
        """
        SELECT DISTINCT
            connection_id,
            connection_name
        FROM dbo.airbyte_ingestion_tables
        WHERE connection_id IS NOT NULL
          AND connection_name IS NOT NULL
        ORDER BY connection_name
        """
    )

    try:
        rows = db.session.execute(sql).mappings().all()
    except Exception as exc:  # pragma: no cover - bảng có thể chưa tồn tại
        raise RuntimeError(
            f"Không thể đọc bảng dbo.airbyte_ingestion_tables: {type(exc).__name__}: {exc}"
        ) from exc

    target_path = _DAGS_DIR / "airbyte_common.py"
    target_path.parent.mkdir(parents=True, exist_ok=True)

    lines: List[str] = []

    # Header & imports
    lines.append('"""')
    lines.append("AUTO-GENERATED FILE - Được sinh bởi Dashboard Config App.")
    lines.append("")
    lines.append(
        "Mapping Airbyte connections dùng trong các DAG, dựa trên bảng "
        "dbo.airbyte_ingestion_tables trong DWH."
    )
    lines.append("")
    lines.append("WARNING:")
    lines.append(
        "- Không nên chỉnh sửa file này bằng tay; hãy dùng Dashboard Config App để regenerate."
    )
    lines.append('"""')
    lines.append("")
    lines.append("from dataclasses import dataclass")
    lines.append("from typing import Dict, Optional")
    lines.append("")
    lines.append("")
    lines.append("# Airbyte connection (to Airbyte server) configured in Airflow Connections UI")
    lines.append('DEFAULT_AIRBYTE_CONN_ID: str = "airbyte_connection"')
    lines.append("")
    lines.append("")
    lines.append("@dataclass(frozen=True)")
    lines.append("class AirbyteConnection:")
    lines.append('    """')
    lines.append("    Cấu hình 1 Airbyte connection.")
    lines.append("")
    lines.append("    Attributes:")
    lines.append("        id:       UUID của connection trong Airbyte.")
    lines.append("        ui_name:  Tên hiển thị trong UI của Airbyte (nên giữ đúng hoặc gần giống).")
    lines.append("        description: Mô tả ngắn gọn business context để dễ bảo trì.")
    lines.append('    """')
    lines.append("")
    lines.append("    id: str")
    lines.append("    ui_name: str")
    lines.append("    description: Optional[str] = None")
    lines.append("")
    lines.append("")
    lines.append(
        "# Mapping các Airbyte connections được dùng trong các DAG.")
    lines.append(
        "# - Key:   airbyte_connection_key (thường trùng với connection_name trong Airbyte).")
    lines.append("# - Value: AirbyteConnection với id (UUID) và tên hiển thị.")
    lines.append("AIRBYTE_CONNECTIONS: Dict[str, AirbyteConnection] = {")

    for row in rows:
        conn_id = row.get("connection_id")
        conn_name = row.get("connection_name") or ""
        if not conn_id or not conn_name:
            continue

        key_literal = json.dumps(conn_name, ensure_ascii=False)
        id_literal = json.dumps(conn_id)
        name_literal = json.dumps(conn_name, ensure_ascii=False)

        lines.append(f"    {key_literal}: AirbyteConnection(")
        lines.append(f"        id={id_literal},")
        lines.append(f"        ui_name={name_literal},")
        lines.append("        description=None,")
        lines.append("    ),")

    lines.append("}")
    lines.append("")
    lines.append("")
    lines.append("def get_airbyte_connection(key: str) -> AirbyteConnection:")
    lines.append('    """')
    lines.append("    Helper để lấy config AirbyteConnection theo key.")
    lines.append("")
    lines.append("    - Giúp tránh phải import trực tiếp UUID trong DAG.")
    lines.append("    - Nếu key không tồn tại sẽ raise KeyError với message rõ ràng.")
    lines.append('    """')
    lines.append("    try:")
    lines.append("        return AIRBYTE_CONNECTIONS[key]")
    lines.append("    except KeyError as exc:")
    lines.append('        raise KeyError(')
    lines.append(
        "            f\"Airbyte connection key '{key}' chưa được khai báo trong "
        "airbyte_common.AIRBYTE_CONNECTIONS.\""
    )
    lines.append("        ) from exc")
    lines.append("")

    content = "\n".join(lines) + "\n"
    target_path.write_text(content, encoding="utf-8")

    return target_path


def _generate_sources_airbyte_yml() -> Path:
    """
    Generate (overwrite) file dbt_project/models/staging/sources_airbyte.yml từ bảng dbo.airbyte_ingestion_tables.

    File này chứa các bảng raw được ingest từ Airbyte, với meta.airbyte_connection_key
    để mapping với connection_id trong airbyte_common.py.

    Bản ghi có ``connection_name`` bắt đầu bằng prefix "cdc" (không phân biệt hoa thường)
    thuộc source ``cdc`` (schema ``cdc``); các bản ghi còn lại thuộc source ``raw`` (schema ``raw``).

    Lưu ý: File sources_manual.yml (nếu có) sẽ chứa các bảng raw khác không từ Airbyte.
    dbt sẽ tự động merge cả 2 file khi compile.
    """
    sql = text(
        """
        SELECT DISTINCT
            stream_name,
            connection_name
        FROM dbo.airbyte_ingestion_tables
        WHERE stream_name IS NOT NULL
          AND connection_name IS NOT NULL
        ORDER BY connection_name, stream_name
        """
    )

    try:
        rows = db.session.execute(sql).mappings().all()
    except Exception as exc:  # pragma: no cover - bảng có thể chưa tồn tại
        raise RuntimeError(
            f"Không thể đọc bảng dbo.airbyte_ingestion_tables: {type(exc).__name__}: {exc}"
        ) from exc

    def _is_cdc_connection(name: str) -> bool:
        return name.lower().startswith("cdc")

    # Group streams theo connection_name, tách raw vs cdc theo prefix connection_name
    raw_by_connection: Dict[str, List[str]] = {}
    cdc_by_connection: Dict[str, List[str]] = {}
    for row in rows:
        stream_name = row.get("stream_name")
        connection_name = row.get("connection_name")
        if not stream_name or not connection_name:
            continue
        bucket = (
            cdc_by_connection
            if _is_cdc_connection(connection_name)
            else raw_by_connection
        )
        if connection_name not in bucket:
            bucket[connection_name] = []
        bucket[connection_name].append(stream_name)

    # Đường dẫn file đích: dbt_project/models/staging/sources_airbyte.yml
    dbt_project_dir = _BASE_DIR.parent / "dbt_project"
    staging_dir = dbt_project_dir / "models" / "staging"
    staging_dir.mkdir(parents=True, exist_ok=True)
    target_path = staging_dir / "sources_airbyte.yml"

    lines: List[str] = []

    # Header
    lines.append("# AUTO-GENERATED FILE - Được sinh bởi Dashboard Config App.")
    lines.append("#")
    lines.append(
        "# File này chứa các bảng raw được ingest từ Airbyte, với meta.airbyte_connection_key"
    )
    lines.append("# để mapping với connection_id trong airbyte_common.py.")
    lines.append("#")
    lines.append(
        "# connection_name bắt đầu bằng prefix \"cdc\" → source cdc (schema cdc); "
        "còn lại → source raw (schema raw)."
    )
    lines.append("#")
    lines.append(
        "# WARNING: Không nên chỉnh sửa file này bằng tay; hãy dùng Dashboard Config App để regenerate."
    )
    lines.append("#")
    lines.append(
        "# Lưu ý: Các bảng raw không từ Airbyte nên được khai báo trong sources_manual.yml"
    )
    lines.append("")
    lines.append("version: 2")
    lines.append("")
    lines.append("sources:")

    def _append_tables_for_source(
        lines_out: List[str],
        source_name: str,
        schema_name: str,
        streams_by_connection: Dict[str, List[str]],
    ) -> None:
        lines_out.append(f"  - name: {source_name}")
        lines_out.append("    database: postgres")
        lines_out.append(f"    schema: {schema_name}")
        lines_out.append("    tables:")
        for connection_name in sorted(streams_by_connection.keys()):
            streams = sorted(streams_by_connection[connection_name])
            for stream_name in streams:
                lines_out.append(f"      - name: {stream_name}")
                lines_out.append("        meta:")
                lines_out.append(f"          airbyte_connection_key: {connection_name}")

    if raw_by_connection:
        _append_tables_for_source(lines, "raw", "raw", raw_by_connection)
    if cdc_by_connection:
        _append_tables_for_source(lines, "cdc", "cdc", cdc_by_connection)
    if not raw_by_connection and not cdc_by_connection:
        _append_tables_for_source(lines, "raw", "raw", {})

    content = "\n".join(lines) + "\n"
    target_path.write_text(content, encoding="utf-8")

    return target_path


def _generate_dag_file(dashboard: DashboardConfig) -> Path:
    """
    Generate DAG file từ template chuẩn cho dashboard hiện tại.
    
    File sẽ được tạo tại: src/dags/flow_<dashboard_code>.py
    """
    code = (dashboard.code or "").strip()
    if not code:
        raise ValueError("Dashboard code không được rỗng khi generate DAG file.")
    
    # Đọc template từ file config/template_dashboard_dag_pipeline.py
    template_path = _BASE_DIR / "config" / "template_dashboard_dag_pipeline.py"
    if not template_path.is_file():
        raise FileNotFoundError(f"Không tìm thấy template DAG: {template_path}")
    
    template_content = template_path.read_text(encoding="utf-8")
    
    # Thay thế các giá trị trong template
    replacements = {
        "tien_do_san_xuat": code,
        "TIEN DO SAN XUAT": dashboard.name.upper(),
        "Tiến độ sản xuất": dashboard.name,
        "datetime(2025, 12, 8)": f"datetime({datetime.now().year}, {datetime.now().month}, {datetime.now().day})",
    }
    
    # Thay thế DASHBOARD_CODE
    template_content = template_content.replace('DASHBOARD_CODE = ""', f'DASHBOARD_CODE = "{code}"')
    
    # Thay thế tên dashboard trong docstring và comments
    template_content = template_content.replace("flow_tien_do_san_xuat", f"flow_{code}")
    template_content = template_content.replace("Tiến độ sản xuất", dashboard.name)
    template_content = template_content.replace("TIEN DO SAN XUAT", dashboard.name.upper())
    
    # Thay thế start_date với năm hiện tại
    import re
    template_content = re.sub(
        r'datetime\(\d{4}, \d{1,2}, \d{1,2}\)',
        f'datetime({datetime.now().year}, {datetime.now().month}, {datetime.now().day})',
        template_content
    )
    
    # Tạo file DAG mới
    dag_filename = f"flow_{code}.py"
    target_path = _DAGS_DIR / dag_filename
    
    # Kiểm tra file đã tồn tại chưa
    if target_path.is_file():
        raise FileExistsError(
            f"File DAG đã tồn tại: {target_path}. "
            "Nếu muốn overwrite, hãy xóa file cũ trước."
        )
    
    target_path.write_text(template_content, encoding="utf-8")
    
    return target_path


def _generate_consolidated_dag_file(pipeline: "PipelineConfig") -> Path:
    """
    Generate DAG file cho consolidated pipeline từ template.

    File sẽ được tạo tại: src/dags/flow_<pipeline_code>.py
    """
    code = (pipeline.code or "").strip()
    if not code:
        raise ValueError("Pipeline code không được rỗng khi generate DAG file.")

    template_path = _BASE_DIR / "config" / "template_consolidated_pipeline.py"
    if not template_path.is_file():
        raise FileNotFoundError(f"Không tìm thấy template consolidated pipeline: {template_path}")

    template_content = template_path.read_text(encoding="utf-8")

    template_content = template_content.replace('PIPELINE_CODE = ""', f'PIPELINE_CODE = "{code}"')

    import re
    template_content = re.sub(
        r'datetime\(\d{4}, \d{1,2}, \d{1,2}\)',
        f'datetime({datetime.now().year}, {datetime.now().month}, {datetime.now().day})',
        template_content,
    )

    dag_filename = f"flow_{code}.py"
    target_path = _DAGS_DIR / dag_filename

    if target_path.is_file():
        raise FileExistsError(
            f"File DAG đã tồn tại: {target_path}. "
            "Nếu muốn overwrite, hãy xóa file cũ trước."
        )

    target_path.write_text(template_content, encoding="utf-8")
    return target_path


def _compute_pipeline_preview(dashboard_ids: List[int]) -> Dict[str, Any]:
    """
    Tính toán preview cho consolidated pipeline:
    - Union Airbyte connection keys (deduped)
    - Union dbt models (deduped)
    - Danh sách dashboards với Power BI info
    """
    dashboards = DashboardConfig.query.filter(
        DashboardConfig.id.in_(dashboard_ids)
    ).all()

    all_airbyte_keys = set()
    all_dbt_models = set()

    for dash in dashboards:
        for conn in dash.airbyte_connections:
            all_airbyte_keys.add(conn.key)
        for model in dash.dbt_models:
            all_dbt_models.add(model.model_name)

    return {
        "dashboards": dashboards,
        "airbyte_keys": sorted(all_airbyte_keys),
        "dbt_models": sorted(all_dbt_models),
        "airbyte_count": len(all_airbyte_keys),
        "dbt_count": len(all_dbt_models),
    }


def _fetch_powerbi_datasets() -> List[Dict[str, Any]]:
    """
    Lấy danh sách Power BI datasets từ bảng dbo.powerbi_datasets (nếu có).
    """
    sql = text(
        """
        SELECT
            dataset_id,
            name,
            workspace_id,
            workspace_name
        FROM dbo.powerbi_datasets
        ORDER BY workspace_name NULLS LAST, name
        """
    )
    try:
        rows = db.session.execute(sql).mappings().all()
    except Exception:  # pragma: no cover
        return []
    return list(rows)


def _fetch_audit_tasks(
    dag_id: Optional[str] = None,
    task_id: Optional[str] = None,
    connection_id: Optional[str] = None,
    limit: int = 200,
) -> List[Dict[str, Any]]:
    """
    Đọc dữ liệu từ bảng dbo.audit_task_execution để hiển thị lịch sử task.
    Có thể filter theo:
      - dag_id
      - task_id
      - airbyte_connection_id (trong extra_json->>'airbyte_connection_id')
    """
    conditions = []
    params: Dict[str, Any] = {"limit": limit}

    if dag_id:
        conditions.append("dag_id = :dag_id")
        params["dag_id"] = dag_id
    if task_id:
        conditions.append("task_id = :task_id")
        params["task_id"] = task_id
    if connection_id:
        conditions.append("extra_json->>'airbyte_connection_id' = :conn_id")
        params["conn_id"] = connection_id

    where_clause = ""
    if conditions:
        where_clause = "WHERE " + " AND ".join(conditions)

    sql_query = text(
        f"""
        SELECT
            dag_id,
            task_id,
            run_id,
            execution_date,
            try_number,
            state,
            start_date,
            end_date,
            duration_seconds,
            operator,
            extra_json->>'airbyte_connection_id' AS airbyte_connection_id,
            extra_json
        FROM dbo.audit_task_execution
        {where_clause}
        ORDER BY execution_date DESC NULLS LAST, id DESC
        LIMIT :limit
        """
    )
    try:
        rows = db.session.execute(sql_query, params).mappings().all()
    except Exception:  # pragma: no cover - bảng có thể chưa tồn tại
        return []
    return list(rows)


def _fetch_airbyte_sync_overview() -> List[Dict[str, Any]]:
    """
    Tổng hợp thông tin sync Airbyte theo connection:
      - connection_id, name, source_name, destination_name
      - last_success_end: end_date gần nhất state='success' của các task Airbyte
    """
    sql_query = text(
        """
        WITH last_success AS (
          SELECT
            extra_json->>'airbyte_connection_id' AS connection_id,
            MAX(end_date) AS last_success_end
          FROM dbo.audit_task_execution
          WHERE state = 'success'
            AND extra_json->>'airbyte_connection_id' IS NOT NULL
          GROUP BY extra_json->>'airbyte_connection_id'
        )
        SELECT
          c.connection_id,
          c.name,
          c.status,
          c.source_name,
          c.destination_name,
          ls.last_success_end
        FROM dbo.airbyte_connections c
        LEFT JOIN last_success ls
          ON c.connection_id = ls.connection_id
        ORDER BY c.name
        """
    )
    try:
        rows = db.session.execute(sql_query).mappings().all()
    except Exception:  # pragma: no cover
        return []
    return list(rows)


def _fetch_airbyte_streams(
    stream_name: Optional[str] = None,
    limit: int = 200,
) -> List[Dict[str, Any]]:
    """
    Tìm kiếm stream (tên bảng ingest từ Airbyte) trong bảng dbo.airbyte_ingestion_tables.

    - stream_name: nếu có, dùng ILIKE '%...%' để filter.
    """
    conditions: List[str] = []
    params: Dict[str, Any] = {"limit": limit}

    if stream_name:
        conditions.append("stream_name ILIKE :stream_name")
        params["stream_name"] = f"%{stream_name}%"

    where_clause = ""
    if conditions:
        where_clause = "WHERE " + " AND ".join(conditions)

    sql_query = text(
        f"""
        SELECT
            connection_id,
            connection_name,
            stream_name
        FROM dbo.airbyte_ingestion_tables
        {where_clause}
        ORDER BY stream_name, connection_name
        LIMIT :limit
        """
    )
    try:
        rows = db.session.execute(sql_query, params).mappings().all()
    except Exception:  # pragma: no cover - bảng có thể chưa tồn tại
        return []
    return list(rows)


@bp.route("/")
@login_required
def index():
    return redirect(url_for("dashboard_config_app.list_dashboards"))


@bp.route("/dashboards")
@login_required
def list_dashboards():
    dashboards = DashboardConfig.query.order_by(DashboardConfig.code).all()
    return render_template("dashboard_list.html", dashboards=dashboards)


@bp.route("/dashboards/new", methods=["GET", "POST"])
@login_required
def create_dashboard():
    """
    Tạo dashboard config mới (thông tin cơ bản).
    Sau khi tạo xong sẽ redirect sang trang chi tiết để cấu hình Airbyte/dbt/Power BI.
    """
    if request.method == "POST":
        code = (request.form.get("code") or "").strip()
        name = (request.form.get("name") or "").strip()
        dag_id = (request.form.get("dag_id") or "").strip()
        schedule_interval = (request.form.get("schedule_interval") or "").strip()
        description = (request.form.get("description") or "").strip() or None

        if not code or not name or not dag_id or not schedule_interval:
            flash("Vui lòng nhập đầy đủ Code, Tên, DAG ID và Lịch chạy.", "danger")
        elif DashboardConfig.query.filter_by(code=code).first():
            flash("Code đã tồn tại, vui lòng chọn code khác.", "danger")
        else:
            dashboard = DashboardConfig(
                code=code,
                name=name,
                dag_id=dag_id,
                schedule_interval=schedule_interval,
                dbt_target="prod",
                description=description,
            )
            db.session.add(dashboard)
            db.session.commit()
            flash("Tạo dashboard config thành công.", "success")
            return redirect(
                url_for("dashboard_config_app.edit_dashboard", dashboard_id=dashboard.id)
            )

    # Render form tạo mới
    return render_template(
        "dashboard_detail.html",
        dashboard=None,
        airbyte_connections=[],
        powerbi_datasets=[],
        airbyte_pairs_text="",
        dbt_models_text="",
    )


@bp.route("/dashboards/<int:dashboard_id>", methods=["GET", "POST"])
@login_required
def edit_dashboard(dashboard_id: int):
    """
    Trang chi tiết 1 dashboard:
    - Thông tin chung (dag_id, schedule, Power BI,...).
    - Danh sách Airbyte connections (key + connection_id).
    - Danh sách dbt models.
    """
    dashboard = DashboardConfig.query.get_or_404(dashboard_id)

    if request.method == "POST":
        section = request.form.get("section") or "basic"

        if section == "basic":
            dashboard.code = (request.form.get("code") or "").strip() or dashboard.code
            dashboard.name = (request.form.get("name") or "").strip() or dashboard.name
            dashboard.dag_id = (request.form.get("dag_id") or "").strip() or dashboard.dag_id
            dashboard.schedule_interval = (
                (request.form.get("schedule_interval") or "").strip()
                or dashboard.schedule_interval
            )
            dashboard.description = (request.form.get("description") or "").strip() or None

            # Chế độ lấy config dbt / Airbyte
            dbt_mode = (request.form.get("dbt_mode") or "").strip().lower()
            if dbt_mode in {"manual", "auto"}:
                dashboard.dbt_mode = dbt_mode

            # dbt target (dev/prod) cho dashboard này
            dbt_target = (request.form.get("dbt_target") or "").strip().lower()
            if dbt_target in {"dev", "prod"}:
                dashboard.dbt_target = dbt_target

            airbyte_mode = (request.form.get("airbyte_mode") or "").strip().lower()
            if airbyte_mode in {"manual", "auto", "mixed"}:
                dashboard.airbyte_mode = airbyte_mode

            # Power BI dataset: chọn từ dropdown (nếu có)
            selected_dataset_id = (request.form.get("powerbi_dataset_id") or "").strip()
            if selected_dataset_id:
                dashboard.powerbi_dataset_id = selected_dataset_id

                # Tìm workspace_id tương ứng nếu có trong bảng metadata
                datasets = _fetch_powerbi_datasets()
                for ds in datasets:
                    if ds.get("dataset_id") == selected_dataset_id:
                        dashboard.powerbi_workspace_id = ds.get("workspace_id")
                        break
            else:
                dashboard.powerbi_dataset_id = None
                dashboard.powerbi_workspace_id = None

            dashboard.is_active = bool(request.form.get("is_active"))

            db.session.commit()
            flash("Đã lưu thông tin chung.", "success")

            # Nếu đang chọn chế độ auto/mixed, tự động auto-fill Airbyte connections & dbt models
            try:
                if dashboard.airbyte_mode in {"auto", "mixed"}:
                    app_logger.info(
                        f"Tự động auto-fill Airbyte connections sau khi lưu thông tin chung",
                        dashboard_code=dashboard.code,
                        section="airbyte",
                        mode=dashboard.airbyte_mode,
                    )
                    # Mô phỏng action='autofill' cho section 'airbyte'
                    DashboardAirbyteConnection.query.filter_by(
                        dashboard_id=dashboard.id
                    ).delete()

                    meta_conns = {
                        c["connection_id"]: c.get("name")
                        for c in _fetch_airbyte_connections()
                    }

                    _, airbyte_keys = get_dbt_models_and_airbyte_keys_for_dashboard(
                        dashboard.code
                    )
                    ab_mod = _airbyte_common_runtime()
                    for key in sorted(airbyte_keys):
                        # Tự động map key -> connection_id từ code (dags.airbyte_common)
                        connection_id = ""
                        connection_name = ""
                        try:
                            airbyte_conf = ab_mod.get_airbyte_connection(key)
                            connection_id = airbyte_conf.id
                            connection_name = airbyte_conf.ui_name
                        except Exception as exc:  # pragma: no cover
                            app_logger.warning(
                                f"Không tìm thấy Airbyte connection trong code cho key '{key}'",
                                dashboard_code=dashboard.code,
                                section="airbyte",
                                key=key,
                                exc_info=exc,
                            )
                        conn = DashboardAirbyteConnection(
                            dashboard_id=dashboard.id,
                            key=key,
                            connection_id=connection_id,
                            connection_name=connection_name
                            or meta_conns.get(connection_id or ""),
                        )
                        db.session.add(conn)

                if dashboard.dbt_mode == "auto":
                    app_logger.info(
                        f"Tự động auto-fill dbt models sau khi lưu thông tin chung",
                        dashboard_code=dashboard.code,
                        section="dbt",
                        mode=dashboard.dbt_mode,
                    )
                    DashboardDbtModel.query.filter_by(dashboard_id=dashboard.id).delete()
                    auto_models, _ = get_dbt_models_and_airbyte_keys_for_dashboard(
                        dashboard.code
                    )
                    for idx, model_name in enumerate(auto_models):
                        db.session.add(
                            DashboardDbtModel(
                                dashboard_id=dashboard.id,
                                model_name=model_name,
                                order_index=idx,
                            )
                        )

                db.session.commit()
            except Exception as exc:  # pragma: no cover
                app_logger.error(
                    f"Lỗi khi auto-fill sau khi lưu basic: {type(exc).__name__}: {exc}",
                    dashboard_code=dashboard.code,
                    section="basic",
                    exc_info=exc,
                )

        elif section == "airbyte":
            action = request.form.get("action") or "save"

            # Xoá toàn bộ mapping cũ rồi insert lại (đơn giản hoá logic)
            DashboardAirbyteConnection.query.filter_by(dashboard_id=dashboard.id).delete()

            meta_conns = {c["connection_id"]: c.get("name") for c in _fetch_airbyte_connections()}

            if dashboard.airbyte_mode in {"auto", "mixed"} and action in {"save", "autofill"}:
                # Lấy gợi ý từ dbt (meta.airbyte_connection_key trong sources)
                app_logger.info(
                    f"Bắt đầu auto-fill Airbyte connections cho dashboard '{dashboard.code}'",
                    dashboard_code=dashboard.code,
                    section="airbyte",
                    mode=dashboard.airbyte_mode,
                )
                try:
                    models_found, airbyte_keys = get_dbt_models_and_airbyte_keys_for_dashboard(
                        dashboard.code
                    )
                    app_logger.info(
                        f"Tìm thấy {len(models_found)} dbt models và {len(airbyte_keys)} Airbyte connection keys từ dbt",
                        dashboard_code=dashboard.code,
                        section="airbyte",
                        models_count=len(models_found),
                        keys=list(airbyte_keys),
                        models_preview=models_found[:5] if models_found else [],
                    )
                    if not airbyte_keys:
                        app_logger.warning(
                            f"Không tìm thấy Airbyte connection keys nào. "
                            f"Có thể do: (1) Models không dùng sources, "
                            f"(2) Sources chưa có meta.airbyte_connection_key trong source.yml",
                            dashboard_code=dashboard.code,
                            section="airbyte",
                        )
                except FileNotFoundError as exc:
                    app_logger.error(
                        f"Không tìm thấy manifest.json: {exc}. "
                        f"Hãy chạy `dbt compile` hoặc `dbt ls` để sinh manifest trước.",
                        dashboard_code=dashboard.code,
                        section="airbyte",
                        exc_info=exc,
                    )
                    airbyte_keys = set()
                except Exception as exc:
                    app_logger.error(
                        f"Lỗi khi gọi helper dbt: {type(exc).__name__}: {exc}",
                        dashboard_code=dashboard.code,
                        section="airbyte",
                        exc_info=exc,
                    )
                    airbyte_keys = set()

                ab_mod = _airbyte_common_runtime()
                for key in sorted(airbyte_keys):
                    # Ưu tiên lấy connection_id từ cấu hình code (dags.airbyte_common)
                    connection_id = ""
                    connection_name = ""
                    try:
                        airbyte_conf = ab_mod.get_airbyte_connection(key)
                        connection_id = airbyte_conf.id
                        connection_name = airbyte_conf.ui_name
                    except Exception as exc:  # pragma: no cover - key có thể chưa được khai báo
                        app_logger.warning(
                            f"Không tìm thấy Airbyte connection trong code cho key '{key}'",
                            dashboard_code=dashboard.code,
                            section="airbyte",
                            key=key,
                            exc_info=exc,
                        )
                        # Fallback: thử lấy từ mapping cũ (nếu có)
                        existing = (
                            DashboardAirbyteConnection.query.filter_by(
                                dashboard_id=dashboard.id, key=key
                            )
                            .first()
                        )
                        if existing:
                            connection_id = existing.connection_id or ""
                            connection_name = existing.connection_name or ""
                        else:
                            # Fallback cuối: chỉ lưu key, để người dùng điền tay sau
                            connection_id = ""
                            connection_name = ""

                    conn = DashboardAirbyteConnection(
                        dashboard_id=dashboard.id,
                        key=key,
                        connection_id=connection_id,
                        connection_name=connection_name
                        or meta_conns.get(connection_id or ""),
                    )
                    db.session.add(conn)

            if dashboard.airbyte_mode in {"manual", "mixed"} and action == "save":
                # Textarea mỗi dòng: key=connection_id
                airbyte_pairs_text = request.form.get("airbyte_pairs_text") or ""
                lines = [ln.strip() for ln in airbyte_pairs_text.splitlines() if ln.strip()]

                for line in lines:
                    if "=" not in line:
                        continue
                    key, connection_id = [p.strip() for p in line.split("=", 1)]
                    if not key or not connection_id:
                        continue
                    conn = DashboardAirbyteConnection(
                        dashboard_id=dashboard.id,
                        key=key,
                        connection_id=connection_id,
                        connection_name=meta_conns.get(connection_id),
                    )
                    db.session.add(conn)

            db.session.commit()
            flash("Đã lưu danh sách Airbyte connections.", "success")

        elif section == "dbt":
            DashboardDbtModel.query.filter_by(dashboard_id=dashboard.id).delete()

            action = request.form.get("action") or "save"

            models_to_save = []

            if dashboard.dbt_mode == "auto" and action in {"save", "autofill"}:
                # Lấy danh sách models từ dbt manifest (tags/meta + upstream)
                app_logger.info(
                    f"Bắt đầu auto-fill dbt models cho dashboard '{dashboard.code}'",
                    dashboard_code=dashboard.code,
                    section="dbt",
                    mode=dashboard.dbt_mode,
                )
                try:
                    auto_models, airbyte_keys_found = get_dbt_models_and_airbyte_keys_for_dashboard(
                        dashboard.code
                    )
                    app_logger.info(
                        f"Tìm thấy {len(auto_models)} dbt models từ dbt",
                        dashboard_code=dashboard.code,
                        section="dbt",
                        models=auto_models[:10],  # Chỉ log 10 đầu để tránh quá dài
                        total_count=len(auto_models),
                    )
                    if not auto_models:
                        app_logger.warning(
                            f"Không tìm thấy dbt models nào. "
                            f"Có thể do: (1) Chưa chạy `dbt compile` để sinh manifest.json, "
                            f"(2) Models chưa có tag '{dashboard.code}' trong tien_do_san_xuat.yml",
                            dashboard_code=dashboard.code,
                            section="dbt",
                        )
                    models_to_save.extend(auto_models)
                except FileNotFoundError as exc:
                    app_logger.error(
                        f"Không tìm thấy manifest.json: {exc}. "
                        f"Hãy chạy `dbt compile` hoặc `dbt ls` để sinh manifest trước.",
                        dashboard_code=dashboard.code,
                        section="dbt",
                        exc_info=exc,
                    )
                except Exception as exc:
                    app_logger.error(
                        f"Lỗi khi gọi helper dbt: {type(exc).__name__}: {exc}",
                        dashboard_code=dashboard.code,
                        section="dbt",
                        exc_info=exc,
                    )

            if dashboard.dbt_mode in {"manual", "mixed"} and action == "save":
                dbt_models_text = request.form.get("dbt_models_text") or ""
                manual_models = [
                    m.strip() for m in dbt_models_text.splitlines() if m.strip()
                ]
                models_to_save.extend(manual_models)

            # Loại bỏ trùng, giữ thứ tự xuất hiện
            seen = set()
            unique_models = []
            for name in models_to_save:
                if name not in seen:
                    seen.add(name)
                    unique_models.append(name)

            for idx, model_name in enumerate(unique_models):
                db.session.add(
                    DashboardDbtModel(
                        dashboard_id=dashboard.id,
                        model_name=model_name,
                        order_index=idx,
                    )
                )
            db.session.commit()
            app_logger.info(
                f"Đã lưu {len(unique_models)} dbt models vào DB",
                dashboard_code=dashboard.code,
                section="dbt",
                saved_count=len(unique_models),
            )
            flash("Đã lưu danh sách dbt models.", "success")

        elif section == "assign_models":
            # Quick assign models cho dashboard này
            selected_models = request.form.getlist("selected_models")
            schema_path = _BASE_DIR.parent / "dbt_project" / "models" / "marts" / "schema.yml"
            
            try:
                # Lấy danh sách dashboards hiện tại của từng model
                models_with_dashboards = get_all_models_with_dashboards(schema_path)
                
                updates: Dict[str, List[str]] = {}
                for model_name in selected_models:
                    # Lấy dashboards hiện tại của model
                    current_dashboards = models_with_dashboards.get(model_name, [])
                    # Thêm dashboard code này vào list (nếu chưa có)
                    if dashboard.code not in current_dashboards:
                        current_dashboards.append(dashboard.code)
                    updates[model_name] = sorted(set(current_dashboards))
                
                # Update schema.yml
                results = update_multiple_models_dashboards(schema_path, updates)
                success_count = sum(1 for v in results.values() if v)
                
                if success_count > 0:
                    app_logger.info(
                        f"Đã assign {success_count} models cho dashboard '{dashboard.code}'",
                        dashboard_code=dashboard.code,
                        section="assign_models",
                        assigned_count=success_count,
                        models=selected_models,
                    )
                    flash(f"Đã assign {success_count} models cho dashboard này!", "success")
                    flash(
                        "⚠️ Lưu ý: Hãy chạy `dbt compile` để manifest.json được cập nhật, sau đó auto-fill sẽ hoạt động.",
                        "info",
                    )
                else:
                    flash("Không có model nào được cập nhật.", "warning")
                    
            except Exception as exc:
                app_logger.error(
                    f"Lỗi khi assign models: {type(exc).__name__}: {exc}",
                    dashboard_code=dashboard.code,
                    section="assign_models",
                    exc_info=exc,
                )
                flash(f"Lỗi khi assign models: {exc}", "danger")

        return redirect(
            url_for("dashboard_config_app.edit_dashboard", dashboard_id=dashboard.id)
        )

    # GET: build dữ liệu hiển thị
    airbyte_connections = _fetch_airbyte_connections()
    powerbi_datasets = _fetch_powerbi_datasets()

    available_config_files = _list_python_config_files()
    selected_config_file = request.args.get("imported_config") or None

    airbyte_pairs_text = "\n".join(
        f"{rel.key}={rel.connection_id}" for rel in dashboard.airbyte_connections
    )
    dbt_models_text = "\n".join(m.model_name for m in dashboard.dbt_models)

    # Lấy danh sách models từ schema.yml để quick assign
    schema_path = _BASE_DIR.parent / "dbt_project" / "models" / "marts" / "schema.yml"
    models_with_dashboards = {}
    try:
        models_with_dashboards = get_all_models_with_dashboards(schema_path)
    except Exception:
        # Nếu không đọc được schema.yml, để rỗng
        pass

    return render_template(
        "dashboard_detail.html",
        dashboard=dashboard,
        airbyte_connections=airbyte_connections,
        powerbi_datasets=powerbi_datasets,
        airbyte_pairs_text=airbyte_pairs_text,
        dbt_models_text=dbt_models_text,
        available_config_files=available_config_files,
        selected_config_file=selected_config_file,
        models_with_dashboards=models_with_dashboards,
    )


@bp.route("/dashboards/<int:dashboard_id>/generate_config", methods=["POST"])
@login_required
def generate_dashboard_config(dashboard_id: int):
    """
    Generate file config Python cho dashboard hiện tại (ví dụ quality_control_config.py).
    """
    dashboard = DashboardConfig.query.get_or_404(dashboard_id)

    try:
        target_path = _generate_dashboard_config_file(dashboard)
        app_logger.info(
            f"Đã generate config file: {target_path}",
            dashboard_code=dashboard.code,
            section="generate_config",
            path=str(target_path),
        )
        flash(
            f"Đã generate file config Python: {target_path.name}", "success"
        )
    except Exception as exc:  # pragma: no cover
        app_logger.error(
            f"Lỗi khi generate dashboard config: {type(exc).__name__}: {exc}",
            dashboard_code=dashboard.code,
            section="generate_config",
            exc_info=exc,
        )
        flash(f"Lỗi khi generate config: {exc}", "danger")

    return redirect(
        url_for("dashboard_config_app.edit_dashboard", dashboard_id=dashboard.id)
    )


@bp.route("/tools/generate_airbyte_common", methods=["GET", "POST"])
@login_required
def generate_airbyte_common():
    """
    Generate (overwrite) file dags/airbyte_common.py từ bảng dbo.airbyte_ingestion_tables.
    
    GET: hiển thị trang form để generate.
    POST: thực hiện generate và redirect về trang chủ.
    """
    if request.method == "POST":
        try:
            target_path = _generate_airbyte_common_file()
            app_logger.info(
                f"Đã generate airbyte_common.py: {target_path}",
                section="generate_airbyte_common",
                path=str(target_path),
            )
            flash(f"Đã generate file dags/airbyte_common.py thành công!", "success")
        except Exception as exc:  # pragma: no cover
            app_logger.error(
                f"Lỗi khi generate airbyte_common.py: {type(exc).__name__}: {exc}",
                section="generate_airbyte_common",
                exc_info=exc,
            )
            flash(f"Lỗi khi generate airbyte_common.py: {exc}", "danger")

        return redirect(url_for("dashboard_config_app.list_dashboards"))

    # GET: hiển thị trang form
    return render_template("generate_airbyte_common.html")


@bp.route("/tools/generate_sources_airbyte", methods=["GET", "POST"])
@login_required
def generate_sources_airbyte():
    """
    Generate (overwrite) file dbt_project/models/staging/sources_airbyte.yml từ bảng dbo.airbyte_ingestion_tables.
    
    GET: hiển thị trang form để generate.
    POST: thực hiện generate và redirect về trang chủ.
    """
    if request.method == "POST":
        try:
            target_path = _generate_sources_airbyte_yml()
            app_logger.info(
                f"Đã generate sources_airbyte.yml: {target_path}",
                section="generate_sources_airbyte",
                path=str(target_path),
            )
            flash(f"Đã generate file dbt_project/models/staging/sources_airbyte.yml thành công!", "success")
        except Exception as exc:  # pragma: no cover
            app_logger.error(
                f"Lỗi khi generate sources_airbyte.yml: {type(exc).__name__}: {exc}",
                section="generate_sources_airbyte",
                exc_info=exc,
            )
            flash(f"Lỗi khi generate sources_airbyte.yml: {exc}", "danger")

        return redirect(url_for("dashboard_config_app.list_dashboards"))

    # GET: hiển thị trang form
    return render_template("generate_sources_airbyte.html")


@bp.route("/wizard/create_pipeline", methods=["GET", "POST"])
@login_required
def wizard_create_pipeline():
    """
    Wizard tạo pipeline DAG với 2 chế độ:

    A) Single: tạo pipeline cho 1 dashboard (flow cũ).
    B) Consolidated: gom nhiều dashboard vào chung 1 pipeline.
       - Union Airbyte connections (dedup) + Union dbt models (dedup).
       - Selective Power BI refresh: mỗi dashboard có refresh_interval_minutes riêng.
       - Batch size = 5, max_active_runs = 1, pool = "dbt_pool".

    Steps:
      1. Chọn chế độ (single / consolidated) và chọn dashboard(s).
      2. Cấu hình pipeline (tên, schedule, batch_size, refresh intervals).
      3. Preview config merge + prerequisites.
      4. Generate DAG file.
      5. Hoàn thành.
    """
    if request.method == "POST":
        step = request.form.get("step", "1")
        mode = request.form.get("mode", "single")

        # ========== SINGLE MODE ==========
        if mode == "single":
            dashboard_id = request.form.get("dashboard_id")

            if step == "1":
                if dashboard_id:
                    return redirect(
                        url_for(
                            "dashboard_config_app.wizard_create_pipeline",
                            dashboard_id=int(dashboard_id),
                            mode="single",
                            step=2,
                        )
                    )
                flash("Vui lòng chọn dashboard config.", "warning")

            elif step == "2":
                dashboard_id = int(request.form.get("dashboard_id") or dashboard_id)
                _handle_prerequisites(request)
                return redirect(
                    url_for(
                        "dashboard_config_app.wizard_create_pipeline",
                        dashboard_id=dashboard_id,
                        mode="single",
                        step=3,
                    )
                )

            elif step == "3":
                dashboard_id = int(request.form.get("dashboard_id") or dashboard_id)
                dashboard = DashboardConfig.query.get_or_404(dashboard_id)
                try:
                    dag_path = _generate_dag_file(dashboard)
                    app_logger.info(
                        f"Đã generate DAG file: {dag_path}",
                        dashboard_code=dashboard.code,
                        section="wizard_create_pipeline",
                        path=str(dag_path),
                    )
                    flash(f"Đã tạo DAG file: {dag_path.name}", "success")
                    return redirect(
                        url_for(
                            "dashboard_config_app.wizard_create_pipeline",
                            dashboard_id=dashboard_id,
                            mode="single",
                            step=4,
                            success=1,
                        )
                    )
                except FileExistsError as exc:
                    flash(f"File DAG đã tồn tại: {exc}", "warning")
                except Exception as exc:
                    app_logger.error(
                        f"Lỗi generate DAG: {type(exc).__name__}: {exc}",
                        dashboard_code=dashboard.code,
                        section="wizard_create_pipeline",
                        exc_info=exc,
                    )
                    flash(f"Lỗi: {exc}", "danger")
                return redirect(
                    url_for(
                        "dashboard_config_app.wizard_create_pipeline",
                        dashboard_id=dashboard_id,
                        mode="single",
                        step=3,
                    )
                )

        # ========== CONSOLIDATED MODE ==========
        elif mode == "consolidated":
            if step == "1":
                selected_ids = request.form.getlist("dashboard_ids")
                if len(selected_ids) < 2:
                    flash("Vui lòng chọn ít nhất 2 dashboard để gộp.", "warning")
                else:
                    ids_param = ",".join(selected_ids)
                    return redirect(
                        url_for(
                            "dashboard_config_app.wizard_create_pipeline",
                            mode="consolidated",
                            dashboard_ids=ids_param,
                            step=2,
                        )
                    )

            elif step == "2":
                ids_str = request.form.get("dashboard_ids", "")
                dashboard_ids = [int(x) for x in ids_str.split(",") if x.strip()]

                pipeline_code = (request.form.get("pipeline_code") or "").strip()
                pipeline_name = (request.form.get("pipeline_name") or "").strip()
                dag_id = (request.form.get("dag_id") or "").strip()
                schedule_interval = (request.form.get("schedule_interval") or "").strip()
                batch_size = int(request.form.get("batch_size") or 5)

                if not pipeline_code or not pipeline_name or not dag_id or not schedule_interval:
                    flash("Vui lòng điền đầy đủ thông tin pipeline.", "danger")
                    ids_param = ",".join(str(x) for x in dashboard_ids)
                    return redirect(
                        url_for(
                            "dashboard_config_app.wizard_create_pipeline",
                            mode="consolidated",
                            dashboard_ids=ids_param,
                            step=2,
                        )
                    )

                existing = PipelineConfig.query.filter_by(code=pipeline_code).first()
                if existing:
                    flash(f"Pipeline code '{pipeline_code}' đã tồn tại.", "danger")
                    ids_param = ",".join(str(x) for x in dashboard_ids)
                    return redirect(
                        url_for(
                            "dashboard_config_app.wizard_create_pipeline",
                            mode="consolidated",
                            dashboard_ids=ids_param,
                            step=2,
                        )
                    )

                pipeline = PipelineConfig(
                    code=pipeline_code,
                    name=pipeline_name,
                    dag_id=dag_id,
                    schedule_interval=schedule_interval,
                    batch_size=batch_size,
                )
                db.session.add(pipeline)
                db.session.flush()

                for dash_id in dashboard_ids:
                    interval_key = f"refresh_interval_{dash_id}"
                    interval_val = int(request.form.get(interval_key) or 60)
                    member = PipelineDashboardMember(
                        pipeline_id=pipeline.id,
                        dashboard_id=dash_id,
                        refresh_interval_minutes=interval_val,
                    )
                    db.session.add(member)

                db.session.commit()

                app_logger.info(
                    f"Đã tạo pipeline '{pipeline_code}' với {len(dashboard_ids)} dashboards",
                    section="wizard_create_pipeline",
                    pipeline_code=pipeline_code,
                    dashboard_ids=dashboard_ids,
                )
                flash(f"Đã tạo pipeline config '{pipeline_name}'.", "success")

                return redirect(
                    url_for(
                        "dashboard_config_app.wizard_create_pipeline",
                        mode="consolidated",
                        pipeline_id=pipeline.id,
                        step=3,
                    )
                )

            elif step == "3":
                _handle_prerequisites(request)
                pipeline_id = request.form.get("pipeline_id")
                return redirect(
                    url_for(
                        "dashboard_config_app.wizard_create_pipeline",
                        mode="consolidated",
                        pipeline_id=pipeline_id,
                        step=4,
                    )
                )

            elif step == "4":
                pipeline_id = int(request.form.get("pipeline_id"))
                pipeline = PipelineConfig.query.get_or_404(pipeline_id)
                try:
                    dag_path = _generate_consolidated_dag_file(pipeline)
                    app_logger.info(
                        f"Đã generate consolidated DAG: {dag_path}",
                        section="wizard_create_pipeline",
                        pipeline_code=pipeline.code,
                        path=str(dag_path),
                    )
                    flash(f"Đã tạo DAG file: {dag_path.name}", "success")
                    return redirect(
                        url_for(
                            "dashboard_config_app.wizard_create_pipeline",
                            mode="consolidated",
                            pipeline_id=pipeline_id,
                            step=5,
                            success=1,
                        )
                    )
                except FileExistsError as exc:
                    flash(f"File DAG đã tồn tại: {exc}", "warning")
                except Exception as exc:
                    app_logger.error(
                        f"Lỗi generate consolidated DAG: {type(exc).__name__}: {exc}",
                        section="wizard_create_pipeline",
                        pipeline_code=pipeline.code,
                        exc_info=exc,
                    )
                    flash(f"Lỗi: {exc}", "danger")
                return redirect(
                    url_for(
                        "dashboard_config_app.wizard_create_pipeline",
                        mode="consolidated",
                        pipeline_id=pipeline_id,
                        step=4,
                    )
                )

    # ========== GET: render wizard ==========
    step = int(request.args.get("step", "1"))
    mode = request.args.get("mode", "single")
    dashboards = DashboardConfig.query.order_by(DashboardConfig.code).all()

    dashboard = None
    dashboard_id = request.args.get("dashboard_id")
    if dashboard_id:
        dashboard = DashboardConfig.query.get(int(dashboard_id))

    pipeline = None
    pipeline_id = request.args.get("pipeline_id")
    if pipeline_id:
        pipeline = PipelineConfig.query.get(int(pipeline_id))

    selected_dashboard_ids = []
    ids_str = request.args.get("dashboard_ids", "")
    if ids_str:
        selected_dashboard_ids = [int(x) for x in ids_str.split(",") if x.strip()]

    preview = None
    if selected_dashboard_ids and step >= 2:
        preview = _compute_pipeline_preview(selected_dashboard_ids)

    airbyte_common_exists = (_DAGS_DIR / "airbyte_common.py").is_file()
    sources_airbyte_exists = (
        _BASE_DIR.parent / "dbt_project" / "models" / "staging" / "sources_airbyte.yml"
    ).is_file()

    pipelines = PipelineConfig.query.order_by(PipelineConfig.code).all()

    return render_template(
        "wizard_create_pipeline.html",
        step=step,
        mode=mode,
        dashboard=dashboard,
        dashboards=dashboards,
        pipeline=pipeline,
        pipelines=pipelines,
        selected_dashboard_ids=selected_dashboard_ids,
        preview=preview,
        airbyte_common_exists=airbyte_common_exists,
        sources_airbyte_exists=sources_airbyte_exists,
    )


def _handle_prerequisites(req) -> None:
    """Xử lý generate prerequisites (airbyte_common.py, sources_airbyte.yml)."""
    gen_airbyte = req.form.get("generate_airbyte_common") == "yes"
    gen_sources = req.form.get("generate_sources_airbyte") == "yes"

    airbyte_common_path = _DAGS_DIR / "airbyte_common.py"
    if gen_airbyte:
        if airbyte_common_path.is_file():
            flash("Bỏ qua airbyte_common.py: đã tồn tại.", "info")
        else:
            try:
                _generate_airbyte_common_file()
                flash("Đã generate airbyte_common.py.", "success")
            except Exception as exc:
                flash(f"Lỗi generate airbyte_common.py: {exc}", "danger")

    sources_path = _BASE_DIR.parent / "dbt_project" / "models" / "staging" / "sources_airbyte.yml"
    if gen_sources:
        if sources_path.is_file():
            flash("Bỏ qua sources_airbyte.yml: đã tồn tại.", "info")
        else:
            try:
                _generate_sources_airbyte_yml()
                flash("Đã generate sources_airbyte.yml.", "success")
            except Exception as exc:
                flash(f"Lỗi generate sources_airbyte.yml: {exc}", "danger")


@bp.route("/dbt/models/manage", methods=["GET", "POST"])
@login_required
def manage_dbt_models():
    """
    Trang quản lý meta.dashboard cho các dbt models.
    
    GET: Hiển thị danh sách models và dashboards hiện tại
    POST: Update meta.dashboard cho các models đã chọn
    """
    # Đường dẫn schema.yml
    schema_path = _BASE_DIR.parent / "dbt_project" / "models" / "marts" / "schema.yml"
    
    if request.method == "POST":
        # Lấy tất cả dashboard codes từ DB
        all_dashboards = DashboardConfig.query.order_by(DashboardConfig.code).all()
        dashboard_codes = [d.code for d in all_dashboards]
        
        # Parse form data: model_name -> list of selected dashboard codes
        updates: Dict[str, List[str]] = {}
        for model_name in request.form.getlist("model_names"):
            selected_dashboards = request.form.getlist(f"dashboards_{model_name}")
            # Chỉ lưu các dashboard codes hợp lệ
            updates[model_name] = [d for d in selected_dashboards if d in dashboard_codes]
        
        try:
            results = update_multiple_models_dashboards(schema_path, updates)
            
            success_count = sum(1 for v in results.values() if v)
            failed_models = [k for k, v in results.items() if not v]
            
            if success_count > 0:
                app_logger.info(
                    f"Đã update meta.dashboard cho {success_count} models",
                    section="manage_dbt_models",
                    updated_count=success_count,
                )
                flash(f"Đã cập nhật {success_count} models thành công!", "success")
            
            if failed_models:
                app_logger.warning(
                    f"Không tìm thấy {len(failed_models)} models trong schema.yml",
                    section="manage_dbt_models",
                    failed_models=failed_models,
                )
                flash(f"Không tìm thấy {len(failed_models)} models: {', '.join(failed_models)}", "warning")

            # Sau khi cập nhật schema.yml, tự động chạy dbt compile (best-effort)
            _run_dbt_compile(section="manage_dbt_models")
            
        except Exception as exc:
            app_logger.error(
                f"Lỗi khi update schema.yml: {type(exc).__name__}: {exc}",
                section="manage_dbt_models",
                exc_info=exc,
            )
            flash(f"Lỗi khi cập nhật schema.yml: {exc}", "danger")
        
        return redirect(url_for("dashboard_config_app.manage_dbt_models"))
    
    # GET: Hiển thị danh sách models và dashboards
    try:
        models_with_dashboards = get_all_models_with_dashboards(schema_path)
        all_models = get_all_models_from_schema(schema_path)
    except FileNotFoundError:
        flash(f"Không tìm thấy file schema.yml tại: {schema_path}", "danger")
        models_with_dashboards = {}
        all_models = []
    except Exception as exc:
        app_logger.error(
            f"Lỗi khi đọc schema.yml: {type(exc).__name__}: {exc}",
            section="manage_dbt_models",
            exc_info=exc,
        )
        flash(f"Lỗi khi đọc schema.yml: {exc}", "danger")
        models_with_dashboards = {}
        all_models = []
    
    # Lấy danh sách dashboards từ DB
    all_dashboards = DashboardConfig.query.order_by(DashboardConfig.code).all()
    
    # Đảm bảo tất cả models đều có trong dict (kể cả chưa có dashboard)
    for model_name in all_models:
        if model_name not in models_with_dashboards:
            models_with_dashboards[model_name] = []
    
    return render_template(
        "manage_dbt_models.html",
        models_with_dashboards=models_with_dashboards,
        all_dashboards=all_dashboards,
        schema_path=schema_path,
    )


@bp.route("/dashboards/<int:dashboard_id>/import_config", methods=["POST"])
@login_required
def import_dashboard_config(dashboard_id: int):
    """
    Import config từ file *_config.py đã chọn vào DB cho dashboard hiện tại.
    """
    dashboard = DashboardConfig.query.get_or_404(dashboard_id)

    filename = (request.form.get("config_file") or "").strip()
    if not filename:
        flash("Vui lòng chọn file config để import.", "warning")
        return redirect(
            url_for("dashboard_config_app.edit_dashboard", dashboard_id=dashboard.id)
        )

    try:
        _import_dashboard_config_file(dashboard, filename)
        db.session.commit()
        app_logger.info(
            f"Đã import config từ file {filename} vào DB",
            dashboard_code=dashboard.code,
            section="import_config",
            filename=filename,
        )
        flash(f"Đã import config từ file: {filename}", "success")
    except Exception as exc:  # pragma: no cover
        db.session.rollback()
        app_logger.error(
            f"Lỗi khi import config từ file {filename}: {type(exc).__name__}: {exc}",
            dashboard_code=dashboard.code,
            section="import_config",
            exc_info=exc,
        )
        flash(f"Lỗi khi import config từ file {filename}: {exc}", "danger")

    return redirect(
        url_for(
            "dashboard_config_app.edit_dashboard",
            dashboard_id=dashboard.id,
            imported_config=filename,
        )
    )


@bp.route("/dashboards/<int:dashboard_id>/delete", methods=["POST"])
@login_required
def delete_dashboard(dashboard_id: int):
    """
    Xoá 1 dashboard config (và các mapping liên quan) khỏi DB.
    """
    dashboard = DashboardConfig.query.get_or_404(dashboard_id)

    # Đơn giản xoá dashboard; quan hệ cascade sẽ xoá luôn airbyte/dbt mappings
    db.session.delete(dashboard)
    db.session.commit()

    flash(f"Đã xoá dashboard '{dashboard.code}'.", "success")
    return redirect(url_for("dashboard_config_app.list_dashboards"))


@bp.route("/logs")
@login_required
def view_logs():
    """
    Trang xem logs để debug.
    Hỗ trợ filter theo dashboard_code, level, section.
    """
    dashboard_code = request.args.get("dashboard_code", "").strip() or None
    level = request.args.get("level", "").strip() or None
    section = request.args.get("section", "").strip() or None
    limit = int(request.args.get("limit", "100"))

    logs = get_logs(
        dashboard_code=dashboard_code,
        level=level,
        section=section,
        limit=limit,
    )

    # Lấy danh sách dashboard codes để filter dropdown
    dashboard_codes = (
        db.session.query(DashboardConfig.code)
        .distinct()
        .order_by(DashboardConfig.code)
        .all()
    )
    dashboard_codes = [row[0] for row in dashboard_codes]

    return render_template(
        "logs.html",
        logs=logs,
        dashboard_code=dashboard_code,
        level=level,
        section=section,
        limit=limit,
        dashboard_codes=dashboard_codes,
    )


@bp.route("/monitor/audit-tasks")
@login_required
def view_audit_tasks():
    """
    Trang xem bảng audit_task_execution để giám sát lịch sử chạy task.
    """
    dag_id = (request.args.get("dag_id") or "").strip() or None
    task_id = (request.args.get("task_id") or "").strip() or None
    connection_id = (request.args.get("connection_id") or "").strip() or None
    limit = int(request.args.get("limit", "200"))

    entries = _fetch_audit_tasks(
        dag_id=dag_id,
        task_id=task_id,
        connection_id=connection_id,
        limit=limit,
    )

    # Lấy danh sách DAG ID & task ID distinct để làm dropdown
    dag_ids = []
    task_ids = []
    try:
        dag_rows = db.session.execute(
            text(
                """
                SELECT DISTINCT dag_id
                FROM dbo.audit_task_execution
                WHERE dag_id IS NOT NULL
                ORDER BY dag_id
                """
            )
        ).scalars().all()
        dag_ids = dag_rows

        task_rows = db.session.execute(
            text(
                """
                SELECT DISTINCT task_id
                FROM dbo.audit_task_execution
                WHERE task_id IS NOT NULL
                ORDER BY task_id
                """
            )
        ).scalars().all()
        task_ids = task_rows
    except Exception:
        dag_ids = []
        task_ids = []

    # Lấy danh sách connection_id từ bảng airbyte_connections để filter
    connections_meta = _fetch_airbyte_connections()

    return render_template(
        "audit_tasks.html",
        entries=entries,
        dag_id=dag_id,
        task_id=task_id,
        connection_id=connection_id,
        limit=limit,
        dag_ids=dag_ids,
        task_ids=task_ids,
        connections_meta=connections_meta,
    )


@bp.route("/monitor/airbyte-sync", methods=["GET", "POST"])
@login_required
def view_airbyte_sync_overview():
    """
    Trang giám sát & chỉnh sửa policy Airbyte sync theo connection:
      - Thông tin connection
      - Lần sync thành công gần nhất (dựa trên audit_task_execution)
      - Policy: min_success_interval_minutes, enabled
    """
    overview = _fetch_airbyte_sync_overview()
    policies_by_conn: Dict[str, AirbyteSyncPolicy] = {
        p.connection_id: p for p in AirbyteSyncPolicy.query.all()
    }

    if request.method == "POST":
        # Cập nhật policy cho từng connection
        for c in overview:
            conn_id = c.get("connection_id")
            if not conn_id:
                continue
            field_prefix = conn_id  # dùng trực tiếp connection_id làm suffix

            min_str = (request.form.get(f"min_interval_{field_prefix}") or "").strip()
            skip_sync = bool(request.form.get(f"skip_sync_{field_prefix}"))

            # Nếu hoàn toàn không cấu hình gì -> xoá policy (nếu tồn tại)
            if not min_str and not skip_sync:
                existing = policies_by_conn.get(conn_id)
                if existing:
                    db.session.delete(existing)
                continue

            # Parse số thập phân (giờ)
            try:
                if min_str:
                    hours = float(min_str)
                    # Đảm bảo giá trị >= 0
                    if hours < 0:
                        hours = 0.0
                else:
                    hours = 0.0
            except (ValueError, TypeError) as exc:
                app_logger.warning(
                    f"Không thể parse min_interval '{min_str}' cho connection {conn_id}: {exc}",
                    section="airbyte_sync_policy",
                    connection_id=conn_id,
                    min_str=min_str,
                )
                hours = 0.0

            policy = policies_by_conn.get(conn_id)
            if not policy:
                policy = AirbyteSyncPolicy(connection_id=conn_id)

            connection_name = c.get("name")
            policy.connection_name = connection_name
            policy.min_success_interval_hours = hours
            policy.skip_sync = skip_sync

            db.session.add(policy)
            
            app_logger.debug(
                f"Đã cập nhật policy cho connection {conn_id}: hours={hours}, skip_sync={skip_sync}",
                section="airbyte_sync_policy",
                connection_id=conn_id,
                hours=hours,
                skip_sync=skip_sync,
            )

        db.session.commit()
        flash("Đã cập nhật Airbyte sync policy.", "success")
        return redirect(url_for("dashboard_config_app.view_airbyte_sync_overview"))

    return render_template(
        "airbyte_sync_overview.html",
        overview=overview,
        policies=policies_by_conn,
    )


@bp.route("/monitor/airbyte-streams")
@login_required
def view_airbyte_streams():
    """
    Trang tìm kiếm stream_name (tên bảng ingest từ Airbyte) theo bảng airbyte_ingestion_tables.
    Người dùng nhập tên bảng, hệ thống trả về các connection_id / connection_name tương ứng.
    """
    stream_name = (request.args.get("stream_name") or "").strip() or None
    limit = int(request.args.get("limit", "200"))

    results = _fetch_airbyte_streams(stream_name=stream_name, limit=limit)

    return render_template(
        "airbyte_stream_search.html",
        stream_name=stream_name or "",
        limit=limit,
        results=results,
    )
