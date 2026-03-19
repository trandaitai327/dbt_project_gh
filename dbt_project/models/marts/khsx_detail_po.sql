{{ config(
    materialized = 'table',
    indexes = [
        {'columns': ['order_id'], 'unique': True, 'type': 'btree'},
        {'columns': ['customer_code'], 'type': 'btree'},
        {'columns': ['min_planned_date_key'], 'type': 'btree'},
        {'columns': ['min_finish_date_key'], 'type': 'btree'}
    ]
) }}

-- ============================================================
-- MODEL: khsx_detail_po
-- PURPOSE: Comprehensive PO detail table for Power BI
--          Combines all PO information from multiple sources
--          Used as detail table in Power BI Shared Dataset
-- ============================================================

WITH
-- CTE 1: Get PO basic info from dim_order
po_basic AS (
    SELECT
        order_id,
        order_key,
        facility,
        order_type,
        lop,
        production_line_id,
        production_line_name,
        group_order,
        last_modify_date,
        -- From bag_summary (already joined in dim_order)
        is_order_in_bagheader,
        max_production_duration_days,
        po_qty_adj,
        min_finish_date,
        min_planned_date,
        diff_day_po,
        -- Sync status
        po_sync_status,
        pct_chua_sync_qty,
        pct_chua_sync_tre_qty,
        pct_chua_sync_chua_toi_han_qty,
        pct_finding_tre_qty,
        pct_finding_dung_han_qty,
        pct_sx_tre_qty,
        chua_sync_qty,
        chua_sync_tre_qty,
        chua_sync_chua_toi_han_qty,
        finding_tre_qty,
        finding_dung_han_qty,
        sx_tre_qty,
        -- Casting status
        po_casting_status,
        pct_casting_dung_han,
        pct_casting_tre,
        pct_chua_casting_tre,
        pct_chua_casting_chua_toi_han,
        casting_dung_han_qty,
        casting_tre_qty,
        chua_casting_tre_qty,
        chua_casting_chua_toi_han_qty,
        -- Packing status
        po_packing_status,
        po_packing_status_2,
        pct_packing_early_qty,
        pct_packing_late_qty,
        pct_not_packing_qty,
        pct_not_packing_late_qty,
        packing_early_qty,
        packing_late_qty,
        not_packing_qty,
        not_packing_late_qty,
        -- Percentages
        pct_packed,
        pct_invoice,
        pct_cancel,
        po_qty_cancel_adj,
        po_actual_qty,
        po_actual_wip_qty_adj,
        po_actual_qty_packing_adj,
        po_actual_qty_invoice_adj,
        thoi_gian_nhan_don,
        thoi_gian_trong_sx,
        min_date_in_wip,
        -- Calculated fields
        remaining_days,
        remaining_days_range,
        qty_po_range,
        diff_day_po_range
    FROM {{ ref('khsx_dim_order') }}
),

-- CTE 2: Get customer_code from followcustomerorder
po_customer AS (
    SELECT DISTINCT
        order_id,
        customer_code
    FROM {{ ref('khsx_stg_followcustomerorder') }}
    WHERE order_id IS NOT NULL
),

-- CTE 3: Get leadtime metrics from fact_leadtime_order
po_leadtime AS (
    SELECT
        order_id,
        customer_code AS leadtime_customer_code,
        min_planned_date AS leadtime_min_planned_date,
        min_date_in_wip,
        max_date_in_wip,
        min_casting_date,
        max_casting_date,
        min_packing_date,
        max_packing_date,
        min_invoice_date,
        max_invoice_date,
        planned_date_key,
        packing_date_key,
        po_actual_qty AS leadtime_po_actual_qty,
        po_bag_count,
        -- F2L leadtime (non-weighted)
        po_f2l_plan_leadtime,
        po_f2l_tsx_leadtime,
        po_f2l_xsx_leadtime,
        po_f2l_wip_leadtime,
        po_f2l_packing_leadtime,
        po_f2l_total_leadtime,
        po_f2l_total_leadtime_plan_invoice,
        -- Weighted average leadtime
        po_weighted_avg_plan_leadtime,
        po_weighted_avg_tsx_leadtime,
        po_weighted_avg_xsx_leadtime,
        po_weighted_avg_wip_leadtime,
        po_weighted_avg_packing_leadtime,
        po_weighted_avg_total_leadtime,
        po_weighted_avg_total_leadtime_plan_invoice,
        -- Percentiles
        po_leadtime_p50,
        po_leadtime_p75,
        po_leadtime_p90,
        po_leadtime_p95
    FROM {{ ref('khsx_fact_leadtime_order') }}
),

-- CTE 4: Get customer info
po_customer_info AS (
    SELECT
        customer_code,
        customer_key,
        customer_name,
        customer_type,
        province_code,
        contract_date,
        last_modified_date
    FROM {{ ref('khsx_dim_customer') }}
),

-- CTE 5: Join all together
final AS (
    SELECT
        -- PO Basic Info
        po.order_id,
        po.order_key,
        po.facility,
        po.order_type,
        po.lop,
        po.production_line_id,
        po.production_line_name,
        po.group_order,
        po.last_modify_date,
        
        -- Customer Info
        COALESCE(pc.customer_code, lt.leadtime_customer_code) AS customer_code,
        cust.customer_key,
        cust.customer_name,
        cust.customer_type,
        cust.province_code,
        cust.contract_date,
        cust.last_modified_date AS customer_last_modified_date,
        
        -- PO Status
        po.is_order_in_bagheader,
        po.max_production_duration_days,
        
        -- PO Quantities
        po.po_qty_adj,
        po.po_qty_cancel_adj,
        po.po_actual_qty,
        po.po_actual_wip_qty_adj,
        po.po_actual_qty_packing_adj,
        po.po_actual_qty_invoice_adj,
        COALESCE(lt.po_bag_count, 0) AS po_bag_count,
        
        -- PO Percentages
        po.pct_packed,
        po.pct_invoice,
        po.pct_cancel,
        
        -- Sync Status
        po.po_sync_status,
        po.pct_chua_sync_qty,
        po.pct_chua_sync_tre_qty,
        po.pct_chua_sync_chua_toi_han_qty,
        po.pct_finding_tre_qty,
        po.pct_finding_dung_han_qty,
        po.pct_sx_tre_qty,
        po.chua_sync_qty,
        po.chua_sync_tre_qty,
        po.chua_sync_chua_toi_han_qty,
        po.finding_tre_qty,
        po.finding_dung_han_qty,
        po.sx_tre_qty,
        
        -- Casting Status
        po.po_casting_status,
        po.pct_casting_dung_han,
        po.pct_casting_tre,
        po.pct_chua_casting_tre,
        po.pct_chua_casting_chua_toi_han,
        po.casting_dung_han_qty,
        po.casting_tre_qty,
        po.chua_casting_tre_qty,
        po.chua_casting_chua_toi_han_qty,
        
        -- Packing Status
        po.po_packing_status,
        po.po_packing_status_2,
        po.pct_packing_early_qty,
        po.pct_packing_late_qty,
        po.pct_not_packing_qty,
        po.pct_not_packing_late_qty,
        po.packing_early_qty,
        po.packing_late_qty,
        po.not_packing_qty,
        po.not_packing_late_qty,
        
        -- PO Dates
        po.min_planned_date,
        po.min_finish_date,
        po.min_date_in_wip,
        lt.max_date_in_wip,
        lt.min_casting_date,
        lt.max_casting_date,
        lt.min_packing_date,
        lt.max_packing_date,
        lt.min_invoice_date,
        lt.max_invoice_date,
        
        -- Date Keys for Power BI relationships
        CAST(TO_CHAR(po.min_planned_date, 'YYYYMMDD') AS INT) AS min_planned_date_key,
        CAST(TO_CHAR(po.min_finish_date, 'YYYYMMDD') AS INT) AS min_finish_date_key,
        lt.planned_date_key,
        lt.packing_date_key,
        
        -- Leadtime Metrics - F2L (First to Last)
        lt.po_f2l_plan_leadtime,
        lt.po_f2l_tsx_leadtime,
        lt.po_f2l_xsx_leadtime,
        lt.po_f2l_wip_leadtime,
        lt.po_f2l_packing_leadtime,
        lt.po_f2l_total_leadtime,
        lt.po_f2l_total_leadtime_plan_invoice,
        
        -- Leadtime Metrics - Weighted Average
        lt.po_weighted_avg_plan_leadtime,
        lt.po_weighted_avg_tsx_leadtime,
        lt.po_weighted_avg_xsx_leadtime,
        lt.po_weighted_avg_wip_leadtime,
        lt.po_weighted_avg_packing_leadtime,
        lt.po_weighted_avg_total_leadtime,
        lt.po_weighted_avg_total_leadtime_plan_invoice,
        
        -- Leadtime Percentiles
        lt.po_leadtime_p50,
        lt.po_leadtime_p75,
        lt.po_leadtime_p90,
        lt.po_leadtime_p95,
        
        -- Calculated Fields
        po.remaining_days,
        po.remaining_days_range,
        po.qty_po_range,
        po.diff_day_po,
        po.diff_day_po_range,
        po.thoi_gian_nhan_don,
        po.thoi_gian_trong_sx
        
    FROM po_basic po
    LEFT JOIN po_customer pc
        ON po.order_id = pc.order_id
    LEFT JOIN po_leadtime lt
        ON po.order_id = lt.order_id
    LEFT JOIN po_customer_info cust
        ON COALESCE(pc.customer_code, lt.leadtime_customer_code) = cust.customer_code
)

SELECT * FROM final
