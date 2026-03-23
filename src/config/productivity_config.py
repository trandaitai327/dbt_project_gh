"""
Config/domain cho Productivity (Năng suất) dashboard.

Mục tiêu:
- Gom các thông tin cấu hình liên quan đến domain Productivity:
  + Power BI workspace / dataset.
  + Danh sách dbt models.
  + Các Airbyte connection keys dùng trong domain này.
"""

from typing import List


# =========================
# Power BI configuration
# =========================

# Workspace ID & Dataset ID dành riêng cho dashboard năng suất (flow_productivity)
POWER_BI_WORKSPACE_ID: str = "974c50a4-a661-4488-a928-50d8c26cfe4e"
POWER_BI_DATASET_ID: str = "cd9238f9-deb2-4164-8ac8-10a1fac31d65"


# =========================
# dbt configuration
# =========================

DBT_MODELS_PRODUCTIVITY: List[str] = [
    # Staging
    "stg_department",
    "stg_employee",
    "stg_hr_employee",
    "stg_hr_checkinout",
    "stg_productivity_factory",
    # Dimensions & Facts
    "dim_date",
    "dim_departments",
    "dim_employee",
    "+fact_productivity",
    "fact_checkinout",
    "dim_hr_employee",
]


# =========================
# Airbyte configuration
# =========================

# Các key này trùng với key trong `airbyte_common.AIRBYTE_CONNECTIONS`
AIRBYTE_CONNECTION_KEYS_PRODUCTIVITY: List[str] = [
    "full__mssql__productivity",
]

