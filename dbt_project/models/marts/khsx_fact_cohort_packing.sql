{{ config(
    materialized = 'table'
) }}

-- ============================================================
-- MODEL: khsx_fact_cohort_packing
-- PURPOSE: Cohort analysis of packing quantity by SO month and packing timing
-- ============================================================

WITH
-- Step 1: Base CTE from sales order with month formatting
base_sales_order AS (
    SELECT
        sales_order_line_key,
        customer_order_id,
        customer_order_line,
        customer_date,
        qty_adj,
        so_progress,
        -- CustomerDateMonth: MM/YYYY format
        TO_CHAR(customer_date, 'MM/YYYY') AS customer_date_month,
        -- CustomerDateMonthSort: YYYYMM format for sorting
        TO_CHAR(customer_date, 'YYYYMM') AS customer_date_month_sort
    FROM {{ ref('khsx_dim_sales_order') }}
),

-- Step 2: Join to bags and derive diff_month & buckets
-- Handle both SO lines with bags and SO lines without bags
so_with_bags AS (
    SELECT
        so.sales_order_line_key,
        so.customer_order_id,
        so.customer_order_line,
        so.customer_date,
        so.customer_date_month,
        so.customer_date_month_sort,
        so.qty_adj AS so_qty_adj,
        so.so_progress,
        bag.packing_date,
        bag.qty_cancelled_adj,
        bag.actual_qty_adj,
        -- Calculate diff_month_packing_so: (year(packing_date) - year(customer_date)) * 12 + (month(packing_date) - month(customer_date))
        CASE
            WHEN bag.packing_date IS NULL THEN NULL
            ELSE (DATE_PART('year', bag.packing_date) - DATE_PART('year', so.customer_date)) * 12 
                 + (DATE_PART('month', bag.packing_date) - DATE_PART('month', so.customer_date))
        END AS diff_month_packing_so
    FROM base_sales_order so
    LEFT JOIN {{ ref('khsx_dim_bag') }} bag
        ON so.customer_order_id = bag.customer_order_id
        AND so.customer_order_line = bag.customer_order_line
),

-- Step 3: Add bucket fields
-- Note: LEFT JOIN ensures SO lines without bags appear with NULL bag fields, which will be assigned to "f. Chưa Packing" bucket
so_with_buckets AS (
    SELECT
        *,
        -- Packing vs SO month range
        CASE
            WHEN packing_date IS NULL THEN 'f. Chưa Packing'
            WHEN diff_month_packing_so >= 4 THEN 'e. > M+3'
            WHEN diff_month_packing_so >= 3 THEN 'd. M+3'
            WHEN diff_month_packing_so >= 2 THEN 'c. M+2'
            WHEN diff_month_packing_so >= 1 THEN 'b. M+1'
            ELSE 'a.M'
        END AS packing_vs_so_month_range,
        -- Packing vs SO month range label
        CASE
            WHEN packing_date IS NULL THEN 'f. Chưa Packing'
            WHEN diff_month_packing_so >= 4 THEN 'e. Sau SO hơn 3 tháng'
            WHEN diff_month_packing_so >= 3 THEN 'd. Sau SO 3 tháng'
            WHEN diff_month_packing_so >= 2 THEN 'c. Sau SO 2 tháng'
            WHEN diff_month_packing_so >= 1 THEN 'b. Sau SO 1 tháng'
            ELSE 'a. Cùng tháng với SO'
        END AS packing_vs_so_month_range_label
    FROM so_with_bags
),

-- Step 4: Aggregate to cohort grain
cohort_aggregated AS (
    SELECT
        customer_date_month,
        customer_date_month_sort,
        packing_vs_so_month_range,
        packing_vs_so_month_range_label,
        -- Qty cancel adj: SUM of qty_cancelled_adj from bags
        COALESCE(SUM(qty_cancelled_adj), 0) AS qty_cancel_adj,
        -- SO Qty: SUM of qty_adj from sales order lines in this cohort
        -- Note: If an SO line has bags in multiple buckets, its qty will be counted in each bucket
        SUM(so_qty_adj) AS so_qty,
        -- SO Qty Chưa Plan: SUM of qty_adj where so_progress = 'Chưa Plan'
        SUM(CASE WHEN so_progress = 'Chưa Plan' THEN so_qty_adj ELSE 0 END) AS so_qty_chua_plan,
        -- Packing Qty: SUM of actual_qty_adj where packing_date is not null
        COALESCE(SUM(CASE WHEN packing_date IS NOT NULL THEN actual_qty_adj ELSE 0 END), 0) AS packing_qty
    FROM so_with_buckets
    GROUP BY
        customer_date_month,
        customer_date_month_sort,
        packing_vs_so_month_range,
        packing_vs_so_month_range_label
)

SELECT
    customer_date_month,
    customer_date_month_sort,
    packing_vs_so_month_range,
    packing_vs_so_month_range_label,
    qty_cancel_adj,
    so_qty,
    so_qty_chua_plan,
    packing_qty,
    -- SO Qty Chưa Packing:
    -- SO Qty - total Packing Qty in SO month - SO Qty Chưa Plan - Qty cancel adj (bucket-level)
    so_qty
        - SUM(packing_qty) OVER (PARTITION BY customer_date_month)
        - so_qty_chua_plan
        - qty_cancel_adj AS so_qty_chua_packing
FROM cohort_aggregated
ORDER BY customer_date_month_sort, packing_vs_so_month_range
