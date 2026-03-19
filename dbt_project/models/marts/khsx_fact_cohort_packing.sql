{{ config(
    materialized = 'table'
) }}

-- ============================================================
-- MODEL: khsx_fact_cohort_packing
-- PURPOSE: Cohort analysis by SO month with planned-base logic
-- ============================================================

WITH
-- Step 1: SO line base
so_line_base AS (
    SELECT
        sales_order_line_key,
        customer_date,
        qty_adj,
        so_progress,
        TO_CHAR(customer_date, 'MM/YYYY') AS customer_date_month,
        TO_CHAR(customer_date, 'YYYYMM') AS customer_date_month_sort
    FROM {{ ref('khsx_dim_sales_order') }}
),

-- Step 2: Monthly SO totals
so_month_base AS (
    SELECT
        customer_date_month,
        customer_date_month_sort,
        SUM(qty_adj) AS so_qty,
        SUM(CASE WHEN so_progress = 'Chưa Plan' THEN qty_adj ELSE 0 END) AS so_qty_chua_plan
    FROM so_line_base
    GROUP BY
        customer_date_month,
        customer_date_month_sort
),

-- Step 3: Packing quantity by SO month and bucket (only planned SO lines)
packed_by_bucket AS (
    SELECT
        so.customer_date_month,
        so.customer_date_month_sort,
        bag.packing_vs_so_month_range,
        SUM(COALESCE(bag.actual_qty_adj, 0)) AS packing_qty
    FROM {{ ref('khsx_dim_bag') }} bag
    INNER JOIN so_line_base so
        ON bag.sales_order_line_key = so.sales_order_line_key
    WHERE
        so.so_progress <> 'Chưa Plan'
        AND bag.packing_date IS NOT NULL
        AND bag.packing_vs_so_month_range IN ('a. M', 'b. M+1', 'c. M+2', 'd. M+3', 'e. >= M+4')
    GROUP BY
        so.customer_date_month,
        so.customer_date_month_sort,
        bag.packing_vs_so_month_range
),

-- Step 4: Cancel quantity by SO month (only planned SO lines)
cancel_by_month AS (
    SELECT
        so.customer_date_month,
        so.customer_date_month_sort,
        SUM(COALESCE(bag.qty_cancelled_adj, 0)) AS qty_cancel_adj
    FROM {{ ref('khsx_dim_bag') }} bag
    INNER JOIN so_line_base so
        ON bag.sales_order_line_key = so.sales_order_line_key
    WHERE so.so_progress <> 'Chưa Plan'
    GROUP BY
        so.customer_date_month,
        so.customer_date_month_sort
),

packed_by_month AS (
    SELECT
        customer_date_month,
        customer_date_month_sort,
        SUM(packing_qty) AS packed_qty_total
    FROM packed_by_bucket
    GROUP BY
        customer_date_month,
        customer_date_month_sort
),

-- Step 5: Monthly planned base and residual "Chưa Packing"
month_metrics AS (
    SELECT
        b.customer_date_month,
        b.customer_date_month_sort,
        b.so_qty,
        b.so_qty_chua_plan,
        (b.so_qty - b.so_qty_chua_plan) AS so_qty_planned_base,
        COALESCE(c.qty_cancel_adj, 0) AS qty_cancel_adj,
        COALESCE(p.packed_qty_total, 0) AS packed_qty_total,
        GREATEST(
            (b.so_qty - b.so_qty_chua_plan)
            - COALESCE(p.packed_qty_total, 0)
            - COALESCE(c.qty_cancel_adj, 0),
            0
        ) AS so_qty_chua_packing
    FROM so_month_base b
    LEFT JOIN cancel_by_month c
        ON b.customer_date_month = c.customer_date_month
        AND b.customer_date_month_sort = c.customer_date_month_sort
    LEFT JOIN packed_by_month p
        ON b.customer_date_month = p.customer_date_month
        AND b.customer_date_month_sort = p.customer_date_month_sort
),

bucket_dim AS (
    SELECT 'a. M' AS packing_vs_so_month_range, 'a. Cùng tháng với SO' AS packing_vs_so_month_range_label
    UNION ALL
    SELECT 'b. M+1', 'b. Sau SO 1 tháng'
    UNION ALL
    SELECT 'c. M+2', 'c. Sau SO 2 tháng'
    UNION ALL
    SELECT 'd. M+3', 'd. Sau SO 3 tháng'
    UNION ALL
    SELECT 'e. >= M+4', 'e. Sau SO hơn 3 tháng'
    UNION ALL
    SELECT 'f. Chưa Packing', 'f. Chưa Packing'
),

month_bucket_grid AS (
    SELECT
        m.customer_date_month,
        m.customer_date_month_sort,
        d.packing_vs_so_month_range,
        d.packing_vs_so_month_range_label
    FROM month_metrics m
    CROSS JOIN bucket_dim d
)

SELECT
    g.customer_date_month,
    g.customer_date_month_sort,
    g.packing_vs_so_month_range,
    g.packing_vs_so_month_range_label,
    CASE
        WHEN g.packing_vs_so_month_range = 'f. Chưa Packing' THEN m.qty_cancel_adj
        ELSE 0
    END AS qty_cancel_adj,
    CASE
        WHEN g.packing_vs_so_month_range = 'f. Chưa Packing' THEN m.so_qty
        ELSE 0
    END AS so_qty,
    CASE
        WHEN g.packing_vs_so_month_range = 'f. Chưa Packing' THEN m.so_qty_chua_plan
        ELSE 0
    END AS so_qty_chua_plan,
    CASE
        WHEN g.packing_vs_so_month_range = 'f. Chưa Packing' THEN m.so_qty_chua_packing
        ELSE COALESCE(p.packing_qty, 0)
    END AS packing_qty,
    CASE
        WHEN g.packing_vs_so_month_range = 'f. Chưa Packing' THEN m.so_qty_chua_packing
        ELSE 0
    END AS so_qty_chua_packing
FROM month_bucket_grid g
LEFT JOIN month_metrics m
    ON g.customer_date_month = m.customer_date_month
    AND g.customer_date_month_sort = m.customer_date_month_sort
LEFT JOIN packed_by_bucket p
    ON g.customer_date_month = p.customer_date_month
    AND g.customer_date_month_sort = p.customer_date_month_sort
    AND g.packing_vs_so_month_range = p.packing_vs_so_month_range
ORDER BY g.customer_date_month_sort, g.packing_vs_so_month_range
