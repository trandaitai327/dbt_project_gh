"""
Helper functions để đọc và cập nhật meta.dashboard trong dbt schema.yml files.

Hỗ trợ:
- Đọc schema.yml và parse structure
- Update meta.dashboard cho một model (hỗ trợ list format)
- Lấy danh sách tất cả models và dashboards của chúng
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional, Set, Any
import yaml


def read_schema_yml(schema_path: Path) -> Dict[str, Any]:
    """
    Đọc và parse YAML file (schema.yml).

    Returns:
        Dict chứa nội dung YAML đã parse.
    """
    if not schema_path.is_file():
        raise FileNotFoundError(f"Không tìm thấy file schema.yml: {schema_path}")

    with schema_path.open("r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def write_schema_yml(schema_path: Path, data: Dict[str, Any]) -> None:
    """
    Ghi data vào schema.yml file.

    Args:
        schema_path: Đường dẫn file schema.yml
        data: Dict chứa nội dung YAML cần ghi
    """
    schema_path.parent.mkdir(parents=True, exist_ok=True)

    with schema_path.open("w", encoding="utf-8") as f:
        yaml.dump(
            data,
            f,
            default_flow_style=False,
            allow_unicode=True,
            sort_keys=False,
            width=120,
        )


def get_all_models_with_dashboards(schema_path: Path) -> Dict[str, List[str]]:
    """
    Lấy danh sách tất cả models và dashboards của chúng từ schema.yml.

    Returns:
        Dict mapping model_name -> list of dashboard codes.
        Ví dụ: {"khsx_fact_leadtime_bag": ["tien_do_san_xuat"], ...}
    """
    schema_data = read_schema_yml(schema_path)
    models_list = schema_data.get("models", [])

    result: Dict[str, List[str]] = {}

    for model_def in models_list:
        model_name = model_def.get("name")
        if not model_name:
            continue

        meta = model_def.get("meta", {})
        dashboard = meta.get("dashboard")

        # Hỗ trợ cả string đơn và list
        if isinstance(dashboard, list):
            result[model_name] = [str(d) for d in dashboard]
        elif isinstance(dashboard, str):
            result[model_name] = [dashboard]
        else:
            result[model_name] = []

    return result


def update_model_dashboard(
    schema_path: Path,
    model_name: str,
    dashboard_codes: List[str],
) -> bool:
    """
    Update meta.dashboard cho một model trong schema.yml.

    Args:
        schema_path: Đường dẫn file schema.yml
        model_name: Tên model cần update
        dashboard_codes: Danh sách dashboard codes (list, có thể rỗng)

    Returns:
        True nếu update thành công, False nếu không tìm thấy model.
    """
    schema_data = read_schema_yml(schema_path)
    models_list = schema_data.get("models", [])

    # Tìm model cần update
    model_found = False
    for model_def in models_list:
        if model_def.get("name") == model_name:
            model_found = True
            # Đảm bảo có key "meta"
            if "meta" not in model_def:
                model_def["meta"] = {}

            # Update meta.dashboard (luôn là list)
            if dashboard_codes:
                model_def["meta"]["dashboard"] = sorted(set(dashboard_codes))
            else:
                # Nếu rỗng, xóa key dashboard khỏi meta
                if "dashboard" in model_def["meta"]:
                    del model_def["meta"]["dashboard"]
                # Nếu meta rỗng, có thể xóa luôn key meta
                if not model_def["meta"]:
                    del model_def["meta"]

            break

    if not model_found:
        return False

    # Ghi lại file
    write_schema_yml(schema_path, schema_data)
    return True


def update_multiple_models_dashboards(
    schema_path: Path,
    updates: Dict[str, List[str]],
) -> Dict[str, bool]:
    """
    Update meta.dashboard cho nhiều models cùng lúc.

    Args:
        schema_path: Đường dẫn file schema.yml
        updates: Dict mapping model_name -> list of dashboard codes

    Returns:
        Dict mapping model_name -> success (True/False)
    """
    schema_data = read_schema_yml(schema_path)
    models_list = schema_data.get("models", [])

    results: Dict[str, bool] = {}

    # Build index: model_name -> model_def
    model_index: Dict[str, Dict[str, Any]] = {}
    for model_def in models_list:
        model_name = model_def.get("name")
        if model_name:
            model_index[model_name] = model_def

    # Update từng model
    for model_name, dashboard_codes in updates.items():
        if model_name not in model_index:
            results[model_name] = False
            continue

        model_def = model_index[model_name]
        # Đảm bảo có key "meta"
        if "meta" not in model_def:
            model_def["meta"] = {}

        # Update meta.dashboard (luôn là list)
        if dashboard_codes:
            model_def["meta"]["dashboard"] = sorted(set(dashboard_codes))
        else:
            # Nếu rỗng, xóa key dashboard khỏi meta
            if "dashboard" in model_def["meta"]:
                del model_def["meta"]["dashboard"]
            # Nếu meta rỗng, có thể xóa luôn key meta
            if not model_def["meta"]:
                del model_def["meta"]

        results[model_name] = True

    # Ghi lại file một lần
    write_schema_yml(schema_path, schema_data)
    return results


def get_all_models_from_schema(schema_path: Path) -> List[str]:
    """
    Lấy danh sách tất cả model names từ schema.yml (không quan tâm dashboard).

    Returns:
        List of model names.
    """
    schema_data = read_schema_yml(schema_path)
    models_list = schema_data.get("models", [])

    return [m.get("name") for m in models_list if m.get("name")]
