{{
    config(
        materialized='incremental',
        unique_key='active_date',
        on_schema_change='fail'
    )
}}

WITH 
base AS (
    SELECT 
        fb.bag_number,
        COALESCE(fb.date_in, fb.date_out) AS date_in_adj,
        COALESCE(fb.date_out, fb.date_in) AS date_out_adj
    FROM {{ ref('fact_bag_process') }} fb
    WHERE fb.wc_name NOT IN ('Packing', 'Cancel')
      AND COALESCE(fb.date_in, fb.date_out) < '2100-01-01'
    {% if is_incremental() %}
      -- Incremental: chỉ xử lý data 7 ngày gần nhất
      AND COALESCE(fb.date_out, fb.date_in) >= CURRENT_DATE - interval '7 days'
    {% else %}
      -- Full refresh: xử lý 90 ngày
      AND COALESCE(fb.date_in, fb.date_out) >= CURRENT_DATE - interval '90 days'
    {% endif %}
),
bag_qty AS (
    SELECT 
        db.bag_number,
        db.qty_adj
    FROM {{ ref('dim_bag') }} db
    WHERE db.order_type = 'P'
),
-- Pre-calculate cnt_days BEFORE expansion (faster!)
bag_date_counts AS (
    SELECT 
        bag_number,
        (date_out_adj::date - date_in_adj::date + 1) AS cnt_days
    FROM base
),
expanded AS (
    SELECT 
        b.bag_number,
        gs::date AS active_date,
        COALESCE(q.qty_adj, 0) AS qty_adj,
        c.cnt_days
    FROM base b
    LEFT JOIN bag_qty q ON b.bag_number = q.bag_number
    LEFT JOIN bag_date_counts c ON b.bag_number = c.bag_number
    CROSS JOIN LATERAL generate_series(
        b.date_in_adj::date, 
        b.date_out_adj::date, 
        '1 day'::interval
    ) AS gs
)
-- Single aggregation - calculate both metrics at once
SELECT 
    active_date,
    SUM(qty_adj) AS qty_adj_per_day,
    SUM(qty_adj / NULLIF(cnt_days, 0)) AS M_qty_adj_for_slicer
FROM expanded
GROUP BY active_date
ORDER BY active_date
