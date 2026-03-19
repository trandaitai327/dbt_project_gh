from textwrap import dedent
from typing import Iterable, List, Optional


# Đường dẫn và cấu hình dbt mặc định cho toàn bộ pipeline
DBT_PROFILES_DIR: str = "/opt/airflow/dbt_project/profiles"
DBT_PROJECT_DIR: str = "/opt/airflow/dbt_project"
DBT_TARGET: str = "prod"  # default fallback nếu DAG không truyền target riêng
DBT_DEBUG: bool = True
DBT_CLEAN_CHECKPOINTS_PATTERN: str = "/opt/airflow/dbt_project/models/**/.ipynb_checkpoints"


def normalize_models(models: Iterable[str]) -> List[str]:
    """
    Chuẩn hoá danh sách model selector:
    - Trim khoảng trắng 2 đầu
    - Bỏ các phần tử rỗng
    """
    normalized: List[str] = []
    for m in models:
        value = str(m).strip()
        if value:
            normalized.append(value)
    return normalized


def build_dbt_run_bash_command(models: Iterable[str], target: Optional[str] = None) -> str:
    """
    Sinh bash_command chuẩn để chạy dbt cho một danh sách models.

    Args:
        models: Iterable các dbt selector (tên model, tag, +model, ...).

    Returns:
        Chuỗi bash hoàn chỉnh dùng cho BashOperator.

    Lợi ích:
        - Gom tất cả logic lệnh dbt vào 1 chỗ để tái sử dụng giữa các DAG.
        - Khi cần đổi profile-dir, project-dir, target, debug... chỉ sửa ở đây.
        - Danh sách models được truyền dưới dạng list trong DAG -> dễ diff & bảo trì.
    """
    model_list = normalize_models(models)
    select_clause = " ".join(model_list)
    debug_flag = "--debug" if DBT_DEBUG else ""
    effective_target = target or DBT_TARGET

    # Sử dụng textwrap.dedent để định nghĩa lệnh nhiều dòng, sau đó strip().
    command = dedent(
        f"""
        echo " Dọn các file .ipynb_checkpoints..."
        rm -rf {DBT_CLEAN_CHECKPOINTS_PATTERN}

        echo " Chạy dbt models..."
        dbt run --profiles-dir {DBT_PROFILES_DIR} \
                --project-dir {DBT_PROJECT_DIR} \
                {debug_flag} \
                --target {effective_target} \
                --select {select_clause}
        """
    ).strip()

    return command

