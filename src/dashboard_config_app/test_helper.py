#!/usr/bin/env python3
"""
Script test helper để debug việc tìm dbt models và Airbyte connections.

Chạy:
    python -m dashboard_config_app.test_helper tien_do_san_xuat
"""

import sys
from pathlib import Path

# Add src vào path để import được jobs
sys.path.insert(0, str(Path(__file__).parent.parent))

from jobs.dbt_dependency_helper import (
    get_dbt_models_and_airbyte_keys_for_dashboard,
    load_manifest,
    _resolve_manifest_path,
)


def main():
    if len(sys.argv) < 2:
        print("Usage: python -m dashboard_config_app.test_helper <dashboard_code>")
        print("Example: python -m dashboard_config_app.test_helper tien_do_san_xuat")
        sys.exit(1)

    dashboard_code = sys.argv[1]

    print(f"\n{'='*60}")
    print(f"Testing helper cho dashboard: {dashboard_code}")
    print(f"{'='*60}\n")

    # 1. Kiểm tra manifest path
    manifest_path = _resolve_manifest_path()
    print(f"1. Manifest path: {manifest_path}")
    print(f"   Exists: {manifest_path.is_file()}\n")

    if not manifest_path.is_file():
        print("❌ ERROR: manifest.json không tồn tại!")
        print("   Hãy chạy: dbt compile --profiles-dir /opt/airflow/dbt_project/profiles --project-dir /opt/airflow/dbt_project")
        sys.exit(1)

    # 2. Load manifest và thống kê
    try:
        manifest = load_manifest()
        nodes = manifest.get("nodes", {})
        models = [n for n in nodes.values() if n.get("resource_type") == "model"]
        print(f"2. Manifest loaded:")
        print(f"   - Tổng số nodes: {len(nodes)}")
        print(f"   - Tổng số models: {len(models)}\n")

        # 3. Tìm models có tag trùng với dashboard_code
        matched_models = []
        for node_id, node in nodes.items():
            if node.get("resource_type") != "model":
                continue
            tags = node.get("tags") or []
            meta = node.get("meta") or {}
            meta_dashboard = meta.get("dashboard") if isinstance(meta, dict) else None

            if dashboard_code in tags or meta_dashboard == dashboard_code:
                matched_models.append({
                    "name": node.get("name"),
                    "tags": tags,
                    "meta_dashboard": meta_dashboard,
                })

        print(f"3. Models có tag/meta trùng với '{dashboard_code}': {len(matched_models)}")
        if matched_models:
            for m in matched_models[:10]:
                print(f"   - {m['name']} (tags: {m['tags']}, meta.dashboard: {m['meta_dashboard']})")
            if len(matched_models) > 10:
                print(f"   ... và {len(matched_models) - 10} models khác")
        else:
            print("   ⚠️  Không tìm thấy model nào!")
            print("\n   Gợi ý:")
            print("   - Kiểm tra file dbt_project/models/tien_do_san_xuat.yml")
            print("   - Đảm bảo các models có tag: tien_do_san_xuat")
            print("   - Chạy lại: dbt compile")
        print()

        # 4. Gọi helper chính
        print(f"4. Gọi get_dbt_models_and_airbyte_keys_for_dashboard('{dashboard_code}')...")
        try:
            models, airbyte_keys = get_dbt_models_and_airbyte_keys_for_dashboard(dashboard_code)
            print(f"\n✅ Kết quả:")
            print(f"   - Dbt models: {len(models)} models")
            if models:
                print(f"     Preview: {models[:10]}")
                if len(models) > 10:
                    print(f"     ... và {len(models) - 10} models khác")
            else:
                print("     ⚠️  Danh sách rỗng!")

            print(f"\n   - Airbyte connection keys: {len(airbyte_keys)} keys")
            if airbyte_keys:
                print(f"     Keys: {sorted(airbyte_keys)}")
            else:
                print("     ⚠️  Không tìm thấy keys nào!")
                print("\n     Gợi ý:")
                print("     - Kiểm tra file dbt_project/models/staging/source.yml")
                print("     - Đảm bảo các sources có meta.airbyte_connection_key")
                print("     - Chạy lại: dbt compile")

        except Exception as exc:
            print(f"\n❌ ERROR: {type(exc).__name__}: {exc}")
            import traceback
            traceback.print_exc()
            sys.exit(1)

    except Exception as exc:
        print(f"\n❌ ERROR khi load manifest: {type(exc).__name__}: {exc}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

    print(f"\n{'='*60}\n")


if __name__ == "__main__":
    main()
