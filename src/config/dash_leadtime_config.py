"""
Config/domain cho Leadtime dashboard.

Mục tiêu:
- Gom các thông tin cấu hình liên quan đến domain này:
  + Power BI workspace / dataset.
  + Danh sách dbt models.
  + Các Airbyte connection keys dùng trong domain này.
"""

from typing import List


# =========================
# Power BI configuration
# =========================

POWER_BI_WORKSPACE_ID: str = "974c50a4-a661-4488-a928-50d8c26cfe4e"
POWER_BI_DATASET_ID: str = "cbca1ab0-7aa7-4797-8a19-1f03feaa4bae"


# =========================
# Airbyte configuration
# =========================

AIRBYTE_CONNECTION_KEYS_DASH_LEADTIME: List[str] = [
    "cdc__mssql__bag__2026",
    "cdc__mssql__bag_header",
    "cdc__mssql__bag_history",
    "cdc__mssql__bag_missing_comp",
    "cdc__mssql__effic",
    "cdc__mssql__follow_customer_order",
    "cdc__mssql__invoice",
    "cdc__mssql__item",
    "cdc__mssql__mpdope",
    "cdc__mssql__order",
    "cdc__mssql__packing",
    "cdc__mssql__packing__2026",
    "file__dim_departments",
    "file__khsx_wc_group_to_production_line",
    "file__wc_name_group_sort",
    "file__wc_quan_ly_tien_do",
    "full__mssql__bag__2024",
    "full__mssql__bag__2025",
    "full__mssql__customer",
    "full__mssql__employee",
    "full__mssql__productivity",
    "mssql__hr_org",
    "mssql__hrm__production_line_transfer",
    "mssql__hrm_employee_checkinout",
]


# =========================
# dbt configuration
# =========================

DBT_TARGET_DASH_LEADTIME: str = "dev"

DBT_MODELS_DASH_LEADTIME: List[str] = [
    "dim_date_productivity",
    "dim_department",
    "dim_departments",
    "dim_employee",
    "dim_productionline",
    "dim_productionprocess",
    "fact_productivity",
    "khsx_dim_bag",
    "khsx_dim_bag_std_time_quy_doi",
    "khsx_dim_customer",
    "khsx_dim_mpdope",
    "khsx_dim_sales_order",
    "khsx_dim_tblitem",
    "khsx_fact_leadtime_bag",
    "khsx_fact_leadtime_executive_summary",
    "khsx_fact_leadtime_order",
    "khsx_fact_mpdope_itemno",
    "khsx_stg_bag_department",
    "khsx_stg_bag_department_wax",
    "khsx_stg_baghistory",
    "khsx_stg_followcustomerorder",
    "khsx_stg_mpdope",
    "khsx_stg_orderdetail",
    "khsx_stg_orderheader",
    "khsx_stg_tblBagMissingComp",
    "khsx_stg_tblcustomer",
    "khsx_stg_tblefficdetail",
    "khsx_stg_tblinvoice",
    "khsx_stg_tblitem",
    "khsx_stg_tblpacking",
    "khsx_stg_wc_name_group_sort",
    "khsx_wc_group_gio_lam_hieu_dung",
    "khsx_wc_quan_ly_tien_do",
    "stg_bagheader",
    "stg_department",
    "stg_department_from_factory",
    "stg_employee",
    "stg_hr_checkinout",
    "stg_hr_department",
    "stg_hr_production_line",
    "stg_hr_production_line_transfer",
    "stg_productivity_factory",
]

