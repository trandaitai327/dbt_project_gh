-- ============================================================
-- RECONCILIATION CHECK: so_qty_month
-- Dashboard: dash_leadtime
-- Spec: src/config/dq_checks/dash_leadtime/so_qty_month.spec.md
--
-- Source: test.khsx_dim_sales_order (mart dim)
-- Target ERP-equivalent: test.khsx_stg_followcustomerorder — cùng công thức qty_adj
--   (raw."tblFollowCustomerOrder" không có cột so_qty_monthly; staging là lớp sau Airbyte)
-- Grain: sales_order_line_key (= customer_order_id || '_' || customer_order_line)
-- Filter: customer_date trong tháng 3/2026
-- ============================================================

WITH source AS (
    SELECT
        sales_order_line_key AS grain_key,
        SUM(qty_adj) AS source_value
    FROM test.khsx_dim_sales_order
    WHERE customer_date::date BETWEEN DATE '2026-03-01' AND DATE '2026-03-31'
    GROUP BY sales_order_line_key
),

target AS (
    SELECT
        CONCAT(customer_order_id::text, '_', customer_order_line::text) AS grain_key,
        SUM(qty_adj) AS target_value
    FROM test.khsx_stg_followcustomerorder
    WHERE customer_date::date BETWEEN DATE '2026-03-01' AND DATE '2026-03-31'
    GROUP BY customer_order_id, customer_order_line
),

comparison AS (
    SELECT
        COALESCE(s.grain_key, t.grain_key) AS grain_key,
        s.source_value,
        t.target_value,
        (COALESCE(t.target_value, 0) - COALESCE(s.source_value, 0)) AS delta,
        CASE
            WHEN s.source_value IS NOT NULL AND s.source_value <> 0
            THEN ROUND(
                (COALESCE(t.target_value, 0) - s.source_value)::numeric
                / s.source_value * 100,
                2
            )
        END AS delta_pct
    FROM source s
    FULL OUTER JOIN target t ON s.grain_key = t.grain_key
)

SELECT
    grain_key,
    source_value,
    target_value,
    delta,
    delta_pct
FROM comparison
WHERE source_value IS DISTINCT FROM target_value
ORDER BY ABS(COALESCE(delta, 0)) DESC
LIMIT 500;
