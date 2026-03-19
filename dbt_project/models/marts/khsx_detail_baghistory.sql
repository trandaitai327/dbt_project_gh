{{ config(
    materialized = 'table',
    indexes = [
        {'columns': ['bag_history_key'], 'unique': True, 'type': 'btree'},
        {'columns': ['bag_number'], 'type': 'btree'},
        {'columns': ['order_id'], 'type': 'btree'},
        {'columns': ['date_in_key'], 'type': 'btree'},
        {'columns': ['wc_name_adj'], 'type': 'btree'}
    ]
) }}

-- ============================================================
-- MODEL: khsx_detail_baghistory
-- PURPOSE: Comprehensive BagHistory detail table for Power BI
--          Combines all BagHistory information from multiple sources
--          Used as detail table in Power BI Shared Dataset
-- ============================================================

WITH
-- CTE 1: Get BagHistory from fact_bag_process (already comprehensive)
baghistory_basic AS (
    SELECT
        bag_history_key,
        bag_number,
        bag_line,
        bag_key,
        -- Workcenter Info
        wc_code,
        wc_name,
        wc_name_adj,
        wc_key,
        -- Dates
        date_in,
        date_out,
        date_in_key,
        date_out_key,
        duration_in_out,
        -- Quantities
        qty,
        weight_in,
        weight_out,
        -- Quality Metrics
        reject_qty,
        reject_weight,
        stone_qty,
        stone_weight,
        dust_weight,
        stone_weight_ws,
        stone_reject,
        -- Workers
        worker_in,
        worker_out,
        for_worker,
        worker_in_key,
        worker_out_key,
        for_worker_key,
        -- Other fields
        type,
        current_id,
        dsp_status,
        sites,
        production_process,
        repair_qty,
        repair_remark,
        source,
        facility,
        order_number,
        origin,
        department_key
    FROM {{ ref('khsx_fact_bag_process') }}
),

-- CTE 2: Get bag info for joining
bag_info AS (
    SELECT DISTINCT
        bag_number,
        order_id,
        item_no,
        drawing_no,
        customer_code,
        planned_date,
        packing_date,
        invoice_date,
        finish_date,
        catagory,
        lop
    FROM {{ ref('khsx_dim_bag') }}
),

-- CTE 3: Get workcenter info
wc_info AS (
    SELECT
        wc_key,
        wc_code,
        wc_name
    FROM {{ ref('khsx_dim_workcenter') }}
),

-- CTE 4: Calculate sequence and current status
baghistory_calc AS (
    SELECT
        *,
        -- Calculate if this is current workcenter (date_out IS NULL)
        CASE 
            WHEN date_out IS NULL THEN TRUE 
            ELSE FALSE 
        END AS is_current_wc,
        -- Calculate sequence number per bag (ROW_NUMBER ordered by date_in)
        ROW_NUMBER() OVER (
            PARTITION BY bag_number 
            ORDER BY date_in, bag_line
        ) AS wc_sequence
    FROM baghistory_basic
),

-- CTE 5: Join with bag info and workcenter info
final AS (
    SELECT
        -- BagHistory Basic Info
        bh.bag_history_key,
        bh.bag_number,
        bh.bag_line,
        bh.bag_key,
        
        -- Bag Info (joined)
        bag.order_id,
        bag.item_no,
        bag.drawing_no,
        bag.customer_code,
        bag.planned_date,
        bag.packing_date,
        bag.invoice_date,
        bag.finish_date,
        bag.catagory,
        bag.lop,
        
        -- Workcenter Info
        bh.wc_code,
        bh.wc_name,
        bh.wc_name_adj,
        bh.wc_key,
        wc.wc_name AS wc_name_from_dim,
        
        -- Dates
        bh.date_in,
        bh.date_out,
        bh.date_in_key,
        bh.date_out_key,
        bh.duration_in_out,
        
        -- Quantities
        bh.qty,
        bh.weight_in,
        bh.weight_out,
        
        -- Quality Metrics
        bh.reject_qty,
        bh.reject_weight,
        bh.stone_qty,
        bh.stone_weight,
        bh.dust_weight,
        bh.stone_weight_ws,
        bh.stone_reject,
        
        -- Workers
        bh.worker_in,
        bh.worker_out,
        bh.for_worker,
        bh.worker_in_key,
        bh.worker_out_key,
        bh.for_worker_key,
        
        -- Calculated Fields
        bh.is_current_wc,
        bh.wc_sequence,
        
        -- Other Fields
        bh.type,
        bh.current_id,
        bh.dsp_status,
        bh.sites,
        bh.production_process,
        bh.repair_qty,
        bh.repair_remark,
        bh.source,
        bh.facility,
        bh.order_number,
        bh.origin,
        bh.department_key
        
    FROM baghistory_calc bh
    LEFT JOIN bag_info bag
        ON bh.bag_number = bag.bag_number
    LEFT JOIN wc_info wc
        ON bh.wc_key = wc.wc_key
)

SELECT * FROM final
