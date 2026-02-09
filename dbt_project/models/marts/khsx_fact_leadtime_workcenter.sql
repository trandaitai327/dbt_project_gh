{{ config(
    materialized = 'table',
    indexes = [
        {'columns': ['bag_number', 'bag_line'], 'type': 'btree'},
        {'columns': ['order_id'], 'type': 'btree'},
        {'columns': ['bom_wc_name'], 'type': 'btree'},
        {'columns': ['workcenter_month_key'], 'type': 'btree'},
        {'columns': ['date_in'], 'type': 'btree'}
    ]
) }}

-- ============================================================
-- MODEL: khsx_fact_leadtime_workcenter
-- PURPOSE: Fact table phân tích leadtime ở cấp độ công đoạn chi tiết (workcenter/process step)
--          Bổ sung cho các model hiện tại chỉ tính ở level cao (Plan, TSX, XSX, WIP, Packing)
--          Tính leadtime chính xác đến giờ (hours) và ngày (days) từ BagHistory
-- ============================================================

WITH
-- CTE 1: Base workcenter leadtime - Join BagHistory với Workcenter Dimension
base_workcenter_leadtime AS (
    SELECT
        bh.bag_number,
        bh.bag_line,
        bh.wc_name_adj,
        bh.date_in,
        bh.date_out,
        CAST(TO_CHAR(bh.date_in,  'YYYYMMDD') AS INTEGER) AS date_in_key,
        CAST(TO_CHAR(bh.date_out, 'YYYYMMDD') AS INTEGER) AS date_out_key,
        bh.worker_in,
        bh.worker_out,
        bh.for_worker,
        -- Calculate leadtime in hours (precise, decimal)
        -- EXTRACT(EPOCH FROM interval) returns seconds, divide by 3600 to get hours
        CASE 
            WHEN bh.date_in IS NOT NULL AND bh.date_out IS NOT NULL
            THEN EXTRACT(EPOCH FROM (bh.date_out - bh.date_in)) / 3600.0
            ELSE NULL
        END AS workcenter_leadtime_hours,
        -- Calculate leadtime in days (derived from hours)
        CASE 
            WHEN bh.date_in IS NOT NULL AND bh.date_out IS NOT NULL
            THEN EXTRACT(EPOCH FROM (bh.date_out - bh.date_in)) / 3600.0 / 24.0
            ELSE NULL
        END AS workcenter_leadtime_days,
        -- Workcenter info from dimension
        wc.step,
        wc.wc_name_group,
        wc.bom_wc_name
    FROM {{ ref('khsx_stg_baghistory') }} bh
    INNER JOIN {{ ref('khsx_wc_quan_ly_tien_do') }} wc
        ON UPPER(bh.wc_name_adj) = UPPER(wc.wc_name_adj)
    WHERE bh.date_in IS NOT NULL
        AND bh.date_out IS NOT NULL
        -- Only include main process steps (from bom_wc_name)
        AND wc.bom_wc_name IS NOT NULL
        AND bh.date_in >= CURRENT_DATE - INTERVAL '7 months'
),

-- CTE 2: Join với Bag Dimension để lấy Order/Customer info
enriched_workcenter_leadtime AS (
    SELECT
        bwl.*,
        b.bag_key,
        b.order_id,
        b.customer_code,
        b.lop,
        b.item_no,
        b.planned_date,
        b.packing_date,
        b.actual_qty_adj,
        -- Month keys for aggregation
        CAST(TO_CHAR(b.planned_date, 'YYYYMM') AS INTEGER) AS planned_month_key,
        CAST(TO_CHAR(b.packing_date, 'YYYYMM') AS INTEGER) AS packing_month_key,
        CAST(TO_CHAR(b.packing_date, 'YYYYMM') AS INTEGER) AS workcenter_month_key
    FROM base_workcenter_leadtime bwl
    LEFT JOIN {{ ref('khsx_dim_bag') }} b
        ON bwl.bag_number = b.bag_number
    WHERE b.is_bag_noi_bo = 'N'  -- Only non-internal bags
),

-- CTE 3: Calculate Weighted Leadtime
weighted_workcenter_leadtime AS (
    SELECT
        *,
        -- Weighted contribution (leadtime * qty) - both hours and days
        -- For weighted average: SUM(weighted_leadtime) / SUM(qty)
        CASE 
            WHEN workcenter_leadtime_hours IS NOT NULL 
                AND actual_qty_adj IS NOT NULL 
                AND actual_qty_adj > 0
            THEN workcenter_leadtime_hours * actual_qty_adj
            ELSE NULL
        END AS workcenter_weighted_leadtime_hours,
        CASE 
            WHEN workcenter_leadtime_days IS NOT NULL 
                AND actual_qty_adj IS NOT NULL 
                AND actual_qty_adj > 0
            THEN workcenter_leadtime_days * actual_qty_adj
            ELSE NULL
        END AS workcenter_weighted_leadtime_days
    FROM enriched_workcenter_leadtime
)

SELECT
    bag_key,
    bag_number,
    bag_line,
    order_id,
    customer_code,
    lop,
    item_no,
    wc_name_adj,
    bom_wc_name,
    step,
    wc_name_group,
    date_in,
    date_out,
    date_in_key,
    date_out_key,
    workcenter_leadtime_hours,
    workcenter_leadtime_days,
    workcenter_weighted_leadtime_hours,
    workcenter_weighted_leadtime_days,
    actual_qty_adj,
    worker_in,
    worker_out,
    for_worker,
    planned_date,
    packing_date,
    planned_month_key,
    packing_month_key,
    workcenter_month_key
FROM weighted_workcenter_leadtime
ORDER BY bag_number, date_in
