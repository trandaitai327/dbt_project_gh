"""
Config/domain cho Tiến độ sản xuất dashboard.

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
POWER_BI_DATASET_ID: str = "66c5a515-c2e2-4583-854a-06c90f078ae2"


# =========================
# Airbyte configuration
# =========================

AIRBYTE_CONNECTION_KEYS_DASH_TIEN_DO_SAN_XUAT: List[str] = [
    "file__dim_departments",
    "file__khsx_wc_group_to_production_line",
    "file__wc_name_group_sort",
    "file__wc_quan_ly_tien_do",
    "cdc__mssql__bag",
    "mssql__bag__2024",
    "mssql__bag__2025",
    "cdc__mssql__bag_header__2026", 
    "cdc__mssql__bag_history__2026", 
    "cdc__mssql__bag_missing_comp",
    "cdc__mssql__catalog",
    "mssql__customer",
    "cdc__mssql__effic",
    "cdc__mssql__follow_customer_order", 
    "mssql__hr_org",
    "mssql__hrm__production_line_transfer",
    "mssql__hrm__view_employee",
    "mssql__hrm_employee_checkinout",
    "cdc__mssql__invoice",
    "cdc__mssql__item",
    "cdc__mssql__mpdope",
    "cdc__mssql__order",
    "cdc__mssql__packing",
    "cdc__mssql__packing__2026",
    "mssql__production__employee",
    "mssql__view_productivity",
]


# =========================
# dbt configuration
# =========================

DBT_TARGET_DASH_TIEN_DO_SAN_XUAT: str = "dev"

DBT_MODELS_DASH_TIEN_DO_SAN_XUAT: List[str] = [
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
    "khsx_dim_date",
    "khsx_dim_departments",
    "khsx_dim_employee",
    "khsx_dim_mpdope",
    "khsx_dim_order",
    "khsx_dim_sales_order",
    "khsx_dim_tblcatalog",
    "khsx_dim_tblitem",
    "khsx_dim_workcenter",
    "khsx_fact_bag_process",
    "khsx_fact_mpdope_itemno",
    "khsx_fact_productivity_department",
    "khsx_fct_bag_summary",
    "khsx_stg_bag_department",
    "khsx_stg_bag_department_wax",
    "khsx_stg_baghistory",
    "khsx_stg_employee",
    "khsx_stg_followcustomerorder",
    "khsx_stg_mpdope",
    "khsx_stg_orderdetail",
    "khsx_stg_orderheader",
    "khsx_stg_tblBagMissingComp",
    "khsx_stg_tblcatalog",
    "khsx_stg_tblcustomer",
    "khsx_stg_tblefficdetail",
    "khsx_stg_tblinvoice",
    "khsx_stg_tblitem",
    "khsx_stg_tblpacking",
    "khsx_stg_wc_name_group_sort",
    "khsx_stg_workcenter",
    "khsx_wc_group_gio_lam_hieu_dung",
    "khsx_wc_name_group_sort",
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

