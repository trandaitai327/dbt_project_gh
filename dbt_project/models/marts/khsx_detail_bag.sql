{{ config(
    materialized = 'table',
    indexes = [
        {'columns': ['bag_number'], 'unique': True, 'type': 'btree'},
        {'columns': ['order_id'], 'type': 'btree'},
        {'columns': ['customer_code'], 'type': 'btree'},
        {'columns': ['planned_date_key'], 'type': 'btree'},
        {'columns': ['packing_date_key'], 'type': 'btree'}
    ]
) }}

-- ============================================================
-- MODEL: khsx_detail_bag
-- PURPOSE: Comprehensive Bag detail table for Power BI
--          Combines all Bag information from multiple sources
--          Used as detail table in Power BI Shared Dataset
-- ============================================================

WITH
-- CTE 1: Get Bag basic info from dim_bag (already comprehensive)
bag_basic AS (
    SELECT
        bag_key,
        bag_number,
        order_id,
        item_no,
        drawing_no,
        catagory,
        customer_code,
        lop,
        -- Quantities
        qty,
        qty_adj,
        actual_qty_adj,
        qty_cancelled,
        qty_cancelled_adj,
        -- Status
        bag_status,
        wc_name_adj,
        wc_name_group_adj,
        department_name,
        department_name_wax,
        -- Dates
        planned_date,
        date_in_wip,
        casting_date_actual,
        packing_date,
        invoice_date,
        finish_date,
        sync_date_target,
        casting_date_target,
        start_date,
        last_job_date,
        customer_date,
        -- Date Keys
        planned_date_key,
        packing_date_key,
        invoice_date_key,
        casting_date_key,
        sync_date_target_key,
        casting_date_target_key,
        finding_in_date_key,
        finding_out_date_key,
        -- Status fields
        sync_status,
        casting_status,
        packing_status,
        packing_status_2,
        -- Calculated fields
        diff_month_planning_packing,
        diff_month_planning_invoice,
        diff_month_so_packing,
        diff_month_so_invoice,
        plan_to_invoice_day_diff,
        plan_to_invoice_month_diff,
        production_duration_days,
        invoice_timing_category,
        packing_vs_so_month_range,
        invoice_vs_so_month_range,
        packing_vs_plan_month_range,
        packing_vs_plan_month_range_label,
        invoice_vs_plan_month_range,
        invoice_vs_plan_month_range_label,
        -- Missing/Issues
        count_findings_missing,
        count_findings_return,
        count_stones_missing,
        count_information,
        count_adjust_mould,
        count_recasting,
        qty_findings_missing,
        qty_findings_return,
        qty_stones_missing,
        qty_information,
        qty_adjust_mould,
        qty_recasting,
        -- Std Time
        bag_std_time,
        bag_remain_std_time,
        bag_pass_std_time,
        wc_std_time,
        -- Other fields
        is_bag_noi_bo,
        is_wc_out,
        is_order_mf,
        not_casting,
        finding_in_actual,
        finding_out_actual,
        qty_adj_tsx_out,
        qty_adj_xsx_out,
        waiting_casting_date_key,
        polishing_date_key,
        total_gio_lam_cua_to,
        total_gio_lam_hieu_dung_cua_line,
        is_serve_casting,
        bom_wc_name,
        step,
        wc_name_group,
        trang_thai_tien_do_wc,
        finish_gap_date,
        line_name,
        line_wax,
        worker_team,
        year_gold,
        origin,
        sites,
        production_process,
        type,
        current_worker_name,
        is_in_bagheader
    FROM {{ ref('khsx_dim_bag') }}
),

-- CTE 2: Get leadtime metrics from fact_leadtime_bag
bag_leadtime AS (
    SELECT
        bag_key,
        bag_number,
        order_id,
        item_no,
        catagory,
        customer_code,
        lop,
        last_job_date,
        planned_date AS leadtime_planned_date,
        date_in_wip AS leadtime_date_in_wip,
        casting_date_actual AS leadtime_casting_date_actual,
        packing_date AS leadtime_packing_date,
        invoice_date AS leadtime_invoice_date,
        actual_qty_adj AS leadtime_actual_qty_adj,
        wc_name_adj AS leadtime_wc_name_adj,
        wc_name_group_adj AS leadtime_wc_name_group_adj,
        department_name AS leadtime_department_name,
        planned_date_key AS leadtime_planned_date_key,
        packing_date_key AS leadtime_packing_date_key,
        invoice_date_key AS leadtime_invoice_date_key,
        casting_date_key AS leadtime_casting_date_key,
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
        -- Leadtime bucket
        plan2packing_leadtime_bucket,
        customer_date AS leadtime_customer_date
    FROM {{ ref('khsx_fact_leadtime_bag') }}
),

-- CTE 3: Get item info
bag_item_info AS (
    SELECT
        item_key,
        drawing_key,
        item_no,
        item_name,
        kind_type,
        item_size,
        net_weight,
        unit,
        type_code,
        item_desc
    FROM {{ ref('khsx_dim_tblitem') }}
),

-- CTE 4: Get customer info
bag_customer_info AS (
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
        -- Bag Basic Info
        bag.bag_key,
        bag.bag_number,
        bag.order_id,
        bag.item_no,
        bag.drawing_no,
        bag.catagory,
        bag.customer_code,
        bag.lop,
        
        -- Customer Info
        cust.customer_key,
        cust.customer_name,
        cust.customer_type,
        cust.province_code,
        cust.contract_date,
        cust.last_modified_date AS customer_last_modified_date,
        
        -- Item Info
        item.item_key,
        item.drawing_key,
        item.item_name,
        item.kind_type,
        item.item_size,
        item.net_weight,
        item.unit,
        item.type_code,
        item.item_desc,
        
        -- Bag Quantities
        bag.qty,
        bag.qty_adj,
        bag.actual_qty_adj,
        bag.qty_cancelled,
        bag.qty_cancelled_adj,
        
        -- Bag Status
        bag.bag_status,
        bag.wc_name_adj,
        bag.wc_name_group_adj,
        bag.department_name,
        bag.department_name_wax,
        bag.bom_wc_name,
        bag.step,
        bag.wc_name_group,
        bag.trang_thai_tien_do_wc,
        
        -- Bag Dates
        bag.planned_date,
        bag.date_in_wip,
        bag.casting_date_actual,
        bag.packing_date,
        bag.invoice_date,
        bag.finish_date,
        bag.sync_date_target,
        bag.casting_date_target,
        bag.start_date,
        bag.last_job_date,
        bag.customer_date,
        bag.finding_in_actual,
        bag.finding_out_actual,
        
        -- Date Keys for Power BI relationships
        bag.planned_date_key,
        bag.packing_date_key,
        bag.invoice_date_key,
        bag.casting_date_key,
        bag.sync_date_target_key,
        bag.casting_date_target_key,
        bag.finding_in_date_key,
        bag.finding_out_date_key,
        
        -- Bag Status Fields
        bag.sync_status,
        bag.casting_status,
        bag.packing_status,
        bag.packing_status_2,
        
        -- Leadtime Metrics (from fact_leadtime_bag)
        lt.plan_leadtime_days,
        lt.tsx_leadtime_days,
        lt.xsx_leadtime_days,
        lt.wip_leadtime_days,
        lt.packing_leadtime_days,
        lt.total_leadtime_days,
        lt.total_leadtime_plan_invoice_days,
        lt.plan2packing_leadtime_bucket,
        
        -- Bag Calculated Fields
        bag.diff_month_planning_packing,
        bag.diff_month_planning_invoice,
        bag.diff_month_so_packing,
        bag.diff_month_so_invoice,
        bag.plan_to_invoice_day_diff,
        bag.plan_to_invoice_month_diff,
        bag.production_duration_days,
        bag.invoice_timing_category,
        bag.packing_vs_so_month_range,
        bag.invoice_vs_so_month_range,
        bag.packing_vs_plan_month_range,
        bag.packing_vs_plan_month_range_label,
        bag.invoice_vs_plan_month_range,
        bag.invoice_vs_plan_month_range_label,
        
        -- Bag Missing/Issues
        bag.count_findings_missing,
        bag.count_findings_return,
        bag.count_stones_missing,
        bag.count_information,
        bag.count_adjust_mould,
        bag.count_recasting,
        bag.qty_findings_missing,
        bag.qty_findings_return,
        bag.qty_stones_missing,
        bag.qty_information,
        bag.qty_adjust_mould,
        bag.qty_recasting,
        
        -- Bag Std Time
        bag.bag_std_time,
        bag.bag_remain_std_time,
        bag.bag_pass_std_time,
        bag.wc_std_time,
        
        -- Other Bag Fields
        bag.is_bag_noi_bo,
        bag.is_wc_out,
        bag.is_order_mf,
        bag.not_casting,
        bag.qty_adj_tsx_out,
        bag.qty_adj_xsx_out,
        bag.waiting_casting_date_key,
        bag.polishing_date_key,
        bag.total_gio_lam_cua_to,
        bag.total_gio_lam_hieu_dung_cua_line,
        bag.is_serve_casting,
        bag.finish_gap_date,
        bag.line_name,
        bag.line_wax,
        bag.worker_team,
        bag.year_gold,
        bag.origin,
        bag.sites,
        bag.production_process,
        bag.type,
        bag.current_worker_name,
        bag.is_in_bagheader
        
    FROM bag_basic bag
    LEFT JOIN bag_leadtime lt
        ON bag.bag_key = lt.bag_key
    LEFT JOIN bag_item_info item
        ON bag.item_no = item.item_no
    LEFT JOIN bag_customer_info cust
        ON bag.customer_code = cust.customer_code
)

SELECT * FROM final
