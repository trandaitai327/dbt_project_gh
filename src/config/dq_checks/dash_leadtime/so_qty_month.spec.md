---
dashboard_code: dash_leadtime
check_name: so_qty_month
check_type: reconciliation
severity: high
owner: chinh_da
source_table: test.khsx_dim_sales_order
target_model: raw."tblFollowCustomerOrder"
grain: order_id
compare_mode: exact
threshold:
  warn_abs: 0
  fail_abs: 1
runtime:
  timeout_seconds: 600
  fail_policy: fail_open
---

## Business Context
kiểm tra sum(qty_adj) tại test.khsx_dim_sales_order với sum(qty_adj) tại raw."tblFollowCustomerOrder" tại tháng 3/2026

## ERP Logic (natural language)
là tổng số sản lượng SO kinh doanh nhận tại 3/2026

## Source Mapping
- Raw table(s): `test.khsx_dim_sales_order`
- Key column(s): `order_id`
- Value column(s): `sum(qty_adj)`
- Filter: CustomerDate between '2026-03-01' and '2026-03-31'

## Target Mapping
- Mart model: `raw."tblFollowCustomerOrder"`
- Key column(s): `order_id`
- Value column(s): `so_qty_monthly`

## Compare Rules
- Mode: exact
- Tolerance: 
- NULL handling: treat as mismatch
- Sample size: 50

## Output Contract
Query MUST return only mismatched rows with columns:
- `grain_key`
- `source_value`
- `target_value`
- `delta`
- `delta_pct`

## Agent Instructions
Generate a PostgreSQL SQL file that:
1. CTE `source`: query from `test.khsx_dim_sales_order` using ERP-equivalent logic
2. CTE `target`: query from `raw."tblFollowCustomerOrder"`
3. CTE `comparison`: FULL OUTER JOIN on grain, calculate delta
4. Final SELECT: only rows where delta != 0 or NULL mismatch
5. Save to: `config/dq_checks/dash_leadtime/so_qty_month.sql`