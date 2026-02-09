{{ config(
    materialized = 'table',
    indexes = [
        {'columns': ['workcenter_month_key', 'bom_wc_name'], 'type': 'btree'},
        {'columns': ['workcenter_month_key'], 'type': 'btree'},
        {'columns': ['bom_wc_name'], 'type': 'btree'},
        {'columns': ['step'], 'type': 'btree'}
    ]
) }}

-- ============================================================
-- MODEL: khsx_fact_leadtime_workcenter_agg
-- PURPOSE: Aggregated model cho workcenter leadtime analysis
--          Pre-aggregate để improve Power BI query performance
--          Granularity: workcenter_month_key + bom_wc_name + order_id (optional)
-- ============================================================

WITH
-- CTE 1: Base aggregation by workcenter và month (pure aggregation, không giữ order_id/customer_code)
workcenter_monthly_agg AS (
    SELECT
        workcenter_month_key,
        bom_wc_name,
        step,
        wc_name_group,
        -- Counts
        COUNT(DISTINCT bag_number) AS bag_count,
        COUNT(DISTINCT order_id) AS order_count,
        COUNT(DISTINCT customer_code) AS customer_count,
        SUM(actual_qty_adj) AS total_qty,
        -- Weighted sums for average calculation
        SUM(workcenter_weighted_leadtime_hours) AS sum_weighted_leadtime_hours,
        SUM(workcenter_weighted_leadtime_days) AS sum_weighted_leadtime_days,
        -- Min/Max
        MIN(workcenter_leadtime_hours) AS min_leadtime_hours,
        MAX(workcenter_leadtime_hours) AS max_leadtime_hours,
        MIN(workcenter_leadtime_days) AS min_leadtime_days,
        MAX(workcenter_leadtime_days) AS max_leadtime_days
    FROM {{ ref('khsx_fact_leadtime_workcenter') }}
    WHERE workcenter_month_key IS NOT NULL
        AND bom_wc_name IS NOT NULL
    GROUP BY 
        workcenter_month_key,
        bom_wc_name,
        step,
        wc_name_group
),

-- CTE 2: Calculate weighted averages
weighted_avg_calc AS (
    SELECT
        *,
        -- Weighted average leadtime
        CASE 
            WHEN total_qty > 0
            THEN sum_weighted_leadtime_hours / total_qty
            ELSE NULL
        END AS avg_leadtime_hours,
        CASE 
            WHEN total_qty > 0
            THEN sum_weighted_leadtime_days / total_qty
            ELSE NULL
        END AS avg_leadtime_days
    FROM workcenter_monthly_agg
),

-- CTE 3: Calculate percentiles từ BASE MODEL (bag-level)
percentiles_by_workcenter AS (
    SELECT
        workcenter_month_key,
        bom_wc_name,
        -- Percentiles for hours (bag-level)
        PERCENTILE_CONT(0.50) WITHIN GROUP (ORDER BY workcenter_leadtime_hours) 
            FILTER (WHERE workcenter_leadtime_hours IS NOT NULL) AS p50_leadtime_hours,
        PERCENTILE_CONT(0.75) WITHIN GROUP (ORDER BY workcenter_leadtime_hours) 
            FILTER (WHERE workcenter_leadtime_hours IS NOT NULL) AS p75_leadtime_hours,
        PERCENTILE_CONT(0.95) WITHIN GROUP (ORDER BY workcenter_leadtime_hours) 
            FILTER (WHERE workcenter_leadtime_hours IS NOT NULL) AS p95_leadtime_hours,
        -- Percentiles for days (bag-level)
        PERCENTILE_CONT(0.50) WITHIN GROUP (ORDER BY workcenter_leadtime_days) 
            FILTER (WHERE workcenter_leadtime_days IS NOT NULL) AS p50_leadtime_days,
        PERCENTILE_CONT(0.75) WITHIN GROUP (ORDER BY workcenter_leadtime_days) 
            FILTER (WHERE workcenter_leadtime_days IS NOT NULL) AS p75_leadtime_days,
        PERCENTILE_CONT(0.95) WITHIN GROUP (ORDER BY workcenter_leadtime_days) 
            FILTER (WHERE workcenter_leadtime_days IS NOT NULL) AS p95_leadtime_days
    FROM {{ ref('khsx_fact_leadtime_workcenter') }}
    WHERE workcenter_month_key IS NOT NULL 
        AND bom_wc_name IS NOT NULL
        AND workcenter_leadtime_hours IS NOT NULL
    GROUP BY workcenter_month_key, bom_wc_name
),

-- CTE 4: Join percentiles back to main data
percentiles_calc AS (
    SELECT
        w.*,
        p.p50_leadtime_hours,
        p.p75_leadtime_hours,
        p.p95_leadtime_hours,
        p.p50_leadtime_days,
        p.p75_leadtime_days,
        p.p95_leadtime_days
    FROM weighted_avg_calc w
    LEFT JOIN percentiles_by_workcenter p
        ON w.workcenter_month_key = p.workcenter_month_key
        AND w.bom_wc_name = p.bom_wc_name
)

SELECT
    workcenter_month_key,
    bom_wc_name,
    step,
    wc_name_group,
    -- Counts
    bag_count,
    order_count,
    customer_count,
    total_qty,
    -- Weighted averages (rounded to 4 decimal places)
    ROUND(avg_leadtime_hours::numeric, 4) AS avg_leadtime_hours,
    ROUND(avg_leadtime_days::numeric, 4) AS avg_leadtime_days,
    -- Min/Max (rounded to 4 decimal places)
    ROUND(min_leadtime_hours::numeric, 4) AS min_leadtime_hours,
    ROUND(max_leadtime_hours::numeric, 4) AS max_leadtime_hours,
    ROUND(min_leadtime_days::numeric, 4) AS min_leadtime_days,
    ROUND(max_leadtime_days::numeric, 4) AS max_leadtime_days,
    -- Percentiles (rounded to 4 decimal places)
    ROUND(p50_leadtime_hours::numeric, 4) AS p50_leadtime_hours,
    ROUND(p75_leadtime_hours::numeric, 4) AS p75_leadtime_hours,
    ROUND(p95_leadtime_hours::numeric, 4) AS p95_leadtime_hours,
    ROUND(p50_leadtime_days::numeric, 4) AS p50_leadtime_days,
    ROUND(p75_leadtime_days::numeric, 4) AS p75_leadtime_days,
    ROUND(p95_leadtime_days::numeric, 4) AS p95_leadtime_days,
    -- Weighted sums (for further aggregation in Power BI, rounded to 4 decimal places)
    ROUND(sum_weighted_leadtime_hours::numeric, 4) AS sum_weighted_leadtime_hours,
    ROUND(sum_weighted_leadtime_days::numeric, 4) AS sum_weighted_leadtime_days
FROM percentiles_calc
ORDER BY workcenter_month_key DESC, bom_wc_name
