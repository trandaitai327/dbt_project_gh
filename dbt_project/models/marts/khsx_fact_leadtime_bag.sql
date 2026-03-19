{{ config(
    materialized = 'table',
    indexes = [
        {'columns': ['bag_number'], 'type': 'btree'},
        {'columns': ['order_id'], 'type': 'btree'},
        {'columns': ['planned_date'], 'type': 'btree'},
        {'columns': ['packing_date'], 'type': 'btree'}
    ]
) }}

-- ============================================================
-- MODEL: khsx_fact_leadtime_bag
-- PURPOSE: Fact table chi tiết leadtime ở cấp Bag
--          Tính toán waterfall leadtime: Plan, TSX, XSX, WIP, Packing, Total
-- ============================================================

WITH
base_bag AS (
    SELECT
        bag_key,
        bag_number,
        order_id,
        item_no,
        catagory,
        customer_code,
        lop,
        planned_date::date AS planned_date,
        date_in_wip::date AS date_in_wip,  
        casting_date_actual::date AS casting_date_actual,  -- TSX out date (cut_carot_out hoặc serve_metal_in)
        packing_date::date AS packing_date,
        invoice_date::date AS invoice_date,
        actual_qty_adj,
        wc_name_adj,
        wc_name_group_adj,
        department_name,
        planned_date_key,
        packing_date_key,
        invoice_date_key,
        casting_date_key,
        last_job_date,
        customer_date
    FROM {{ ref('khsx_dim_bag') }}
    WHERE is_bag_noi_bo = 'N'  -- Chỉ lấy bag không phải nội bộ
    AND packing_date is not null
),

-- Tính toán leadtime cho từng giai đoạn
leadtime_calc AS (
    SELECT
        *,
        -- Plan Leadtime: từ planned_date đến date_in_wip
        CASE 
            WHEN planned_date IS NOT NULL AND date_in_wip IS NOT NULL 
            THEN (date_in_wip - planned_date)::integer  
            ELSE NULL
        END AS plan_leadtime_days,
        
        -- TSX Leadtime: từ date_in_wip đến casting_date_actual (TSX out)
        CASE 
            WHEN date_in_wip IS NOT NULL AND casting_date_actual IS NOT NULL 
            THEN (casting_date_actual - date_in_wip)::integer
            ELSE NULL
        END AS tsx_leadtime_days,
        
        -- XSX Leadtime: từ casting_date_actual đến packing_date
        CASE 
            WHEN casting_date_actual IS NOT NULL AND packing_date IS NOT NULL 
            THEN (packing_date - casting_date_actual)::integer
            ELSE NULL
        END AS xsx_leadtime_days,
        
        -- WIP Total Leadtime: từ date_in_wip đến packing_date
        CASE 
            WHEN date_in_wip IS NOT NULL AND packing_date IS NOT NULL 
            THEN (packing_date - date_in_wip)::integer
            ELSE NULL
        END AS wip_leadtime_days,
        
        -- Packing Leadtime: từ packing_date đến invoice_date
        CASE 
            WHEN packing_date IS NOT NULL AND invoice_date IS NOT NULL 
            THEN (invoice_date - packing_date)::integer
            ELSE NULL
        END AS packing_leadtime_days,
        
        -- Total Leadtime (Plan to Packing)
        CASE 
            WHEN planned_date IS NOT NULL AND packing_date IS NOT NULL 
            THEN (packing_date - planned_date)::integer
            ELSE NULL
        END AS total_leadtime_days,
        
        -- Total Leadtime (Plan to Invoice)
        CASE 
            WHEN planned_date IS NOT NULL AND invoice_date IS NOT NULL 
            THEN (invoice_date - planned_date)::integer
            ELSE NULL
        END AS total_leadtime_plan_invoice_days
    FROM base_bag
),

-- Tính weighted leadtime (có trọng số theo qty)
-- Lưu ý: Đây là "weighted contribution" của bag, chưa phải weighted average
-- Weighted Average sẽ được tính ở cấp Order: SUM(bag_weighted_leadtime) / SUM(actual_qty_adj)
-- Công thức: bag_weighted_leadtime = leadtime_days * actual_qty_adj
-- Mục đích: Chuẩn bị dữ liệu để aggregate lên cấp Order
weighted_leadtime AS (
    SELECT
        *,
        -- Weighted contribution cho từng giai đoạn (leadtime * qty)
        -- Sẽ được chia cho tổng qty ở cấp Order để có weighted average
        CASE 
            WHEN plan_leadtime_days IS NOT NULL AND actual_qty_adj > 0
            THEN plan_leadtime_days * actual_qty_adj
            ELSE NULL
        END AS bag_weighted_plan_leadtime,
        
        CASE 
            WHEN tsx_leadtime_days IS NOT NULL AND actual_qty_adj > 0
            THEN tsx_leadtime_days * actual_qty_adj
            ELSE NULL
        END AS bag_weighted_tsx_leadtime,
        
        CASE 
            WHEN xsx_leadtime_days IS NOT NULL AND actual_qty_adj > 0
            THEN xsx_leadtime_days * actual_qty_adj
            ELSE NULL
        END AS bag_weighted_xsx_leadtime,
        
        CASE 
            WHEN wip_leadtime_days IS NOT NULL AND actual_qty_adj > 0
            THEN wip_leadtime_days * actual_qty_adj
            ELSE NULL
        END AS bag_weighted_wip_leadtime,
        
        CASE 
            WHEN packing_leadtime_days IS NOT NULL AND actual_qty_adj > 0
            THEN packing_leadtime_days * actual_qty_adj
            ELSE NULL
        END AS bag_weighted_packing_leadtime,
        
        CASE 
            WHEN total_leadtime_days IS NOT NULL AND actual_qty_adj > 0
            THEN total_leadtime_days * actual_qty_adj
            ELSE NULL
        END AS bag_weighted_total_leadtime,
        
        CASE 
            WHEN total_leadtime_plan_invoice_days IS NOT NULL AND actual_qty_adj > 0
            THEN total_leadtime_plan_invoice_days * actual_qty_adj
            ELSE NULL
        END AS bag_weighted_total_leadtime_plan_invoice
    FROM leadtime_calc
)

SELECT
    bag_key,
    bag_number,
    order_id,
    item_no,
    catagory,
    customer_code,
    lop,
    last_job_date,
    planned_date,
    date_in_wip,
    casting_date_actual,
    packing_date,
    invoice_date,
    actual_qty_adj,
    wc_name_adj,
    wc_name_group_adj,
    department_name,
    planned_date_key,
    packing_date_key,
    invoice_date_key,
    casting_date_key,
    -- Leadtime metrics (calendar days)
    plan_leadtime_days,
    tsx_leadtime_days,
    xsx_leadtime_days,
    wip_leadtime_days,
    packing_leadtime_days,
    total_leadtime_days,
    total_leadtime_plan_invoice_days,
    -- Weighted leadtime (for aggregation)
    bag_weighted_plan_leadtime,
    bag_weighted_tsx_leadtime,
    bag_weighted_xsx_leadtime,
    bag_weighted_wip_leadtime,
    bag_weighted_packing_leadtime,
    bag_weighted_total_leadtime,
    bag_weighted_total_leadtime_plan_invoice,
    CASE
        WHEN total_leadtime_days IS NULL THEN NULL
        WHEN total_leadtime_days <= 5 THEN '0-5 days'
        WHEN total_leadtime_days <= 10 THEN '6-10 days'
        WHEN total_leadtime_days <= 15 THEN '11-15 days'
        WHEN total_leadtime_days <= 20 THEN '16-20 days'
        WHEN total_leadtime_days <= 25 THEN '21-25 days'
        WHEN total_leadtime_days <= 30 THEN '26-30 days'
        WHEN total_leadtime_days <= 40 THEN '31-40 days'
        WHEN total_leadtime_days <= 50 THEN '41-50 days'
        WHEN total_leadtime_days <= 60 THEN '51-60 days'
        ELSE '>60 days'
    END AS plan2packing_leadtime_bucket,
    customer_date
FROM weighted_leadtime
