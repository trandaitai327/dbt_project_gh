from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple


MANIFEST_DEFAULT_PATH = os.getenv(
    "DBT_MANIFEST_PATH",
    # Mặc định theo layout trong repo hiện tại
    "/opt/airflow/dbt_project/target/manifest.json",
)


@dataclass(frozen=True)
class DbtModelInfo:
    unique_id: str
    name: str
    resource_type: str
    tags: List[str]
    meta: Dict[str, object]
    depends_on_nodes: List[str]


def _resolve_manifest_path(manifest_path: Optional[str] = None) -> Path:
    """
    Xác định đường dẫn manifest.json.

    Ưu tiên tham số truyền vào, sau đó DBT_MANIFEST_PATH,
    cuối cùng fallback sang dbt_project/target/manifest.json trong repo.
    """
    if manifest_path:
        return Path(manifest_path)

    # Nếu MANIFEST_DEFAULT_PATH tồn tại thì dùng
    p = Path(MANIFEST_DEFAULT_PATH)
    if p.is_file():
        return p

    # Fallback: relative path khi chạy trong repo
    repo_manifest = Path(__file__).resolve().parents[2] / "dbt_project" / "target" / "manifest.json"
    return repo_manifest


def load_manifest(manifest_path: Optional[str] = None) -> Dict[str, object]:
    """
    Đọc dbt manifest.json vào memory.
    """
    path = _resolve_manifest_path(manifest_path)
    if not path.is_file():
        raise FileNotFoundError(
            f"Không tìm thấy dbt manifest.json tại: {path}. "
            "Hãy chạy `dbt compile` hoặc `dbt ls` để sinh manifest trước."
        )

    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def _iter_models(manifest: Dict[str, object]) -> List[DbtModelInfo]:
    """
    Trả về danh sách tất cả models trong manifest dưới dạng DbtModelInfo.
    """
    nodes = manifest.get("nodes", {})
    models: List[DbtModelInfo] = []
    for unique_id, node in nodes.items():
        if node.get("resource_type") != "model":
            continue
        models.append(
            DbtModelInfo(
                unique_id=unique_id,
                name=node.get("name"),
                resource_type=node.get("resource_type"),
                tags=node.get("tags") or [],
                meta=node.get("meta") or {},
                depends_on_nodes=node.get("depends_on", {}).get("nodes") or [],
            )
        )
    return models


def list_models_for_dashboard(
    dashboard_code: str,
    manifest: Optional[Dict[str, object]] = None,
    include_upstream: bool = True,
) -> List[str]:
    """
    Lấy danh sách dbt models (theo tên) dành cho 1 dashboard.

    Tiêu chí chọn:
    - Model có tag == dashboard_code (vd: 'tien_do_san_xuat').
    - Hoặc meta.dashboard == dashboard_code.

    Nếu include_upstream=True:
    - Lấy thêm toàn bộ upstream models (theo depends_on.nodes) cho các model đã chọn.
    - Điều này tương đương ý tưởng selector `tag:xxx+` trong dbt, nhưng chạy bằng Python.
    """
    if manifest is None:
        manifest = load_manifest()

    models = _iter_models(manifest)

    # 1. Chọn các model "top-level" cho dashboard
    selected_ids: Set[str] = set()
    for m in models:
        meta_dashboard = None
        if isinstance(m.meta, dict):
            meta_dashboard = m.meta.get("dashboard")

        # Hỗ trợ meta.dashboard là string đơn hoặc list
        is_match = False
        if dashboard_code in m.tags:
            is_match = True
        elif isinstance(meta_dashboard, list):
            is_match = dashboard_code in meta_dashboard
        elif isinstance(meta_dashboard, str):
            is_match = meta_dashboard == dashboard_code

        if is_match:
            selected_ids.add(m.unique_id)

    if not include_upstream:
        # Trả về theo thứ tự tên model (ổn định)
        names = sorted(
            {m.name for m in models if m.unique_id in selected_ids},
            key=lambda x: x or "",
        )
        return names

    # 2. Mở rộng thêm toàn bộ upstream (BFS) trên graph depends_on.nodes
    graph: Dict[str, List[str]] = {}
    for m in models:
        graph[m.unique_id] = m.depends_on_nodes

    visited: Set[str] = set()
    queue: List[str] = list(selected_ids)

    while queue:
        current = queue.pop(0)
        if current in visited:
            continue
        visited.add(current)

        for upstream in graph.get(current, []):
            if upstream.startswith("model."):  # chỉ quan tâm upstream là model
                if upstream not in visited:
                    queue.append(upstream)

    # 3. Chuyển unique_id -> tên model và sort ổn định
    names = sorted(
        {m.name for m in models if m.unique_id in visited},
        key=lambda x: x or "",
    )
    return names


def list_airbyte_keys_for_models(
    model_unique_ids: List[str],
    manifest: Optional[Dict[str, object]] = None,
) -> Set[str]:
    """
    Từ danh sách model unique_ids, suy ra các Airbyte connection keys cần thiết.

    Logic:
    - Với mỗi model trong manifest (theo unique_id):
      - Đọc depends_on.nodes, lọc các node bắt đầu bằng 'source.'.
      - Tra sang manifest['sources'][source_id] để lấy meta.airbyte_connection_key.
    - Trả về set các airbyte_connection_key (loại bỏ None).
    """
    if manifest is None:
        manifest = load_manifest()

    nodes = manifest.get("nodes", {})
    sources = manifest.get("sources", {})

    # Build index: unique_id -> depends_on.nodes
    depends_index: Dict[str, List[str]] = {}
    for unique_id, node in nodes.items():
        if node.get("resource_type") != "model":
            continue
        depends_index[unique_id] = node.get("depends_on", {}).get("nodes") or []

    airbyte_keys: Set[str] = set()

    for model_id in model_unique_ids:
        for dep in depends_index.get(model_id, []):
            if not dep.startswith("source."):
                continue
            src = sources.get(dep)
            if not isinstance(src, dict):
                continue
            meta = src.get("meta") or {}
            if not isinstance(meta, dict):
                continue
            key = meta.get("airbyte_connection_key")
            if key:
                airbyte_keys.add(str(key))

    return airbyte_keys


def get_dbt_models_and_airbyte_keys_for_dashboard(
    dashboard_code: str,
    manifest_path: Optional[str] = None,
) -> Tuple[List[str], Set[str]]:
    """
    API chính dùng cho DAG:

        models, airbyte_keys = get_dbt_models_and_airbyte_keys_for_dashboard(\"tien_do_san_xuat\")

    - models: danh sách tên dbt models (theo tag/meta + toàn bộ upstream).
    - airbyte_keys: set các airbyte_connection_key suy ra từ meta trong sources.
    """
    import logging

    logger = logging.getLogger(__name__)

    # Resolve manifest path và log
    resolved_path = _resolve_manifest_path(manifest_path)
    logger.debug(f"Đang tìm manifest tại: {resolved_path}")
    if not resolved_path.is_file():
        raise FileNotFoundError(
            f"Không tìm thấy dbt manifest.json tại: {resolved_path}. "
            "Hãy chạy `dbt compile` hoặc `dbt ls` để sinh manifest trước."
        )

    manifest = load_manifest(manifest_path)
    logger.debug(f"Đã load manifest, có {len(manifest.get('nodes', {}))} nodes")

    # Lấy danh sách models cho dashboard (theo tag/meta + upstream)
    models = _iter_models(manifest)
    logger.debug(f"Tổng số models trong manifest: {len(models)}")

    selected_ids: List[str] = []
    matched_models_info = []

    for m in models:
        meta_dashboard = None
        if isinstance(m.meta, dict):
            meta_dashboard = m.meta.get("dashboard")

        # Hỗ trợ meta.dashboard là string đơn hoặc list
        is_match = False
        if dashboard_code in m.tags:
            is_match = True
        elif isinstance(meta_dashboard, list):
            is_match = dashboard_code in meta_dashboard
        elif isinstance(meta_dashboard, str):
            is_match = meta_dashboard == dashboard_code

        if is_match:
            selected_ids.append(m.unique_id)
            matched_models_info.append({
                "name": m.name,
                "tags": m.tags,
                "meta_dashboard": meta_dashboard,
            })

    logger.info(
        f"Tìm thấy {len(selected_ids)} models có tag/meta trùng với '{dashboard_code}': "
        f"{[m['name'] for m in matched_models_info[:5]]}"
        + (f" ... và {len(matched_models_info) - 5} models khác" if len(matched_models_info) > 5 else "")
    )

    if not selected_ids:
        logger.warning(
            f"Không tìm thấy model nào có tag '{dashboard_code}' hoặc meta.dashboard='{dashboard_code}'. "
            f"Ví dụ tags của một số models: {[m.tags[:2] for m in models[:3] if m.tags]}"
        )

    # Mở rộng upstream cho các model đã chọn
    if selected_ids:
        # Tái sử dụng logic trong list_models_for_dashboard để lấy đầy đủ upstream theo tên
        model_names_with_upstream = list_models_for_dashboard(
            dashboard_code, manifest=manifest, include_upstream=True
        )
        logger.info(
            f"Sau khi mở rộng upstream, có tổng {len(model_names_with_upstream)} models: "
            f"{model_names_with_upstream[:10]}"
            + (f" ... và {len(model_names_with_upstream) - 10} models khác" if len(model_names_with_upstream) > 10 else "")
        )
        # Map ngược tên -> unique_id cho việc suy ra airbyte keys
        name_to_id: Dict[str, str] = {
            m.name: m.unique_id for m in models if m.name in model_names_with_upstream
        }
        model_ids_for_airbyte = list(name_to_id.values())
    else:
        model_names_with_upstream = []
        model_ids_for_airbyte = []
        logger.warning(f"Không có models nào được chọn, trả về danh sách rỗng")

    # Suy ra Airbyte keys
    airbyte_keys = list_airbyte_keys_for_models(model_ids_for_airbyte, manifest=manifest)
    logger.info(
        f"Tìm thấy {len(airbyte_keys)} Airbyte connection keys từ sources: {sorted(airbyte_keys)}"
    )

    return model_names_with_upstream, airbyte_keys


