{{ config(
    materialized = 'table',
    indexes = [
        {'columns': ['order_id'], 'unique': True, 'type': 'btree'},
        {'columns': ['customer_code'], 'type': 'btree'},
        {'columns': ['min_planned_date'], 'type': 'btree'},
        {'columns': ['max_packing_date'], 'type': 'btree'}
    ]
) }}

-- ============================================================
-- MODEL: khsx_fact_leadtime_order
-- PURPOSE: Fact table tổng hợp leadtime ở cấp PO/Order
--          Tính toán cả F2L (First to Last) và Weighted Average leadtime
-- ============================================================

WITH
-- CTE 1: Tính toán cơ bản và F2L metrics
bag_aggregation AS (
    SELECT
        order_id,
        MAX(customer_code) AS customer_code,  -- Lấy customer_code (thường giống nhau cho cùng order_id)
        -- Min/Max dates cho F2L calculation
        -- F2L = First to Last: từ bag đầu tiên đến bag cuối cùng
        MIN(planned_date) AS min_planned_date,
        MIN(date_in_wip) AS min_date_in_wip,
        MAX(date_in_wip) AS max_date_in_wip,  -- Bag cuối cùng vào WIP
        MIN(casting_date_actual) AS min_casting_date,
        MAX(casting_date_actual) AS max_casting_date,
        MIN(packing_date) AS min_packing_date,  -- Bag đầu tiên packing
        MAX(packing_date) AS max_packing_date,
        MIN(invoice_date) AS min_invoice_date,  -- Bag đầu tiên invoice
        MAX(invoice_date) AS max_invoice_date,
        -- Date keys để join với dim_date trong Power BI
        -- Dùng MIN để lấy date key của bag đầu tiên (phù hợp cho phân tích theo tháng nhận đơn)
        MIN(planned_date_key) AS planned_date_key,
        -- Dùng MAX để lấy date key của bag cuối cùng (phù hợp cho phân tích theo tháng hoàn thành)
        MAX(packing_date_key) AS packing_date_key,
        
        -- Aggregated quantities
        -- Xử lý edge cases: chỉ sum actual_qty_adj > 0, NULL/0 được coi là 0
        -- Đảm bảo po_actual_qty >= 0 và không NULL
        COALESCE(SUM(CASE WHEN actual_qty_adj IS NOT NULL AND actual_qty_adj > 0 THEN actual_qty_adj ELSE 0 END), 0) AS po_actual_qty,
        COUNT(DISTINCT bag_number) AS po_bag_count,
        
        -- Sum weighted leadtimes cho Weighted Average
        SUM(bag_weighted_plan_leadtime) AS sum_weighted_plan_leadtime,
        SUM(bag_weighted_tsx_leadtime) AS sum_weighted_tsx_leadtime,
        SUM(bag_weighted_xsx_leadtime) AS sum_weighted_xsx_leadtime,
        SUM(bag_weighted_wip_leadtime) AS sum_weighted_wip_leadtime,
        SUM(bag_weighted_packing_leadtime) AS sum_weighted_packing_leadtime,
        SUM(bag_weighted_total_leadtime) AS sum_weighted_total_leadtime,
        SUM(bag_weighted_total_leadtime_plan_invoice) AS sum_weighted_total_leadtime_plan_invoice,
        
        -- Sum weighted F2L leadtime (để tính weighted average của F2L khi aggregate)
        -- F2L weighted = F2L × qty (sẽ được tính sau khi có F2L)
        
        -- Sum actual_qty_adj for bags with valid leadtime (for weighted average denominator)
        -- Xử lý edge cases: chỉ tính qty > 0 và không NULL
        COALESCE(SUM(CASE WHEN plan_leadtime_days IS NOT NULL AND actual_qty_adj IS NOT NULL AND actual_qty_adj > 0 THEN actual_qty_adj ELSE 0 END), 0) AS qty_with_plan_leadtime,
        COALESCE(SUM(CASE WHEN tsx_leadtime_days IS NOT NULL AND actual_qty_adj IS NOT NULL AND actual_qty_adj > 0 THEN actual_qty_adj ELSE 0 END), 0) AS qty_with_tsx_leadtime,
        COALESCE(SUM(CASE WHEN xsx_leadtime_days IS NOT NULL AND actual_qty_adj IS NOT NULL AND actual_qty_adj > 0 THEN actual_qty_adj ELSE 0 END), 0) AS qty_with_xsx_leadtime,
        COALESCE(SUM(CASE WHEN wip_leadtime_days IS NOT NULL AND actual_qty_adj IS NOT NULL AND actual_qty_adj > 0 THEN actual_qty_adj ELSE 0 END), 0) AS qty_with_wip_leadtime,
        COUNT(DISTINCT CASE WHEN plan_leadtime_days IS NOT NULL AND actual_qty_adj IS NOT NULL AND actual_qty_adj > 0 THEN order_id END) AS order_count_plan_stage,
        COUNT(DISTINCT CASE WHEN tsx_leadtime_days IS NOT NULL AND actual_qty_adj IS NOT NULL AND actual_qty_adj > 0 THEN order_id END) AS order_count_tsx_stage,
        COUNT(DISTINCT CASE WHEN xsx_leadtime_days IS NOT NULL AND actual_qty_adj IS NOT NULL AND actual_qty_adj > 0 THEN order_id END) AS order_count_xsx_stage,
        COUNT(DISTINCT CASE WHEN packing_leadtime_days IS NOT NULL AND actual_qty_adj IS NOT NULL AND actual_qty_adj > 0 THEN order_id END) AS order_count_packing_invoice_stage,
        COALESCE(SUM(CASE WHEN packing_leadtime_days IS NOT NULL AND actual_qty_adj IS NOT NULL AND actual_qty_adj > 0 THEN actual_qty_adj ELSE 0 END), 0) AS qty_with_packing_leadtime,
        COALESCE(SUM(CASE WHEN total_leadtime_days IS NOT NULL AND actual_qty_adj IS NOT NULL AND actual_qty_adj > 0 THEN actual_qty_adj ELSE 0 END), 0) AS qty_with_total_leadtime,
        COALESCE(SUM(CASE WHEN total_leadtime_plan_invoice_days IS NOT NULL AND actual_qty_adj IS NOT NULL AND actual_qty_adj > 0 THEN actual_qty_adj ELSE 0 END), 0) AS qty_with_total_leadtime_plan_invoice
        
    FROM {{ ref('khsx_fact_leadtime_bag') }}
    WHERE order_id IS NOT NULL
    GROUP BY order_id
),

-- CTE 2: Tính weighted leadtime cho các giai đoạn theo điều kiện serve
-- Đúc: chỉ lấy bag có is_serve_casting = 1, leadtime = casting_date_actual - date_in_wip
-- HTJ: chỉ lấy bag có is_serve_findings = 1, leadtime = finding_out_actual - date_in_wip
serve_stage_aggregation AS (
    SELECT
        b.order_id,
        COALESCE(
            SUM(
                CASE
                    WHEN d.is_serve_casting = 1
                        AND b.date_in_wip IS NOT NULL
                        AND b.casting_date_actual IS NOT NULL
                        AND b.actual_qty_adj IS NOT NULL
                        AND b.actual_qty_adj > 0
                    THEN ((b.casting_date_actual - b.date_in_wip)::integer * b.actual_qty_adj)
                    ELSE 0
                END
            ),
            0
        ) AS sum_weighted_casting_serve_leadtime,
        COALESCE(
            SUM(
                CASE
                    WHEN d.is_serve_casting = 1
                        AND b.date_in_wip IS NOT NULL
                        AND b.casting_date_actual IS NOT NULL
                        AND b.actual_qty_adj IS NOT NULL
                        AND b.actual_qty_adj > 0
                    THEN b.actual_qty_adj
                    ELSE 0
                END
            ),
            0
        ) AS qty_with_casting_serve_leadtime,
        COALESCE(
            SUM(
                CASE
                    WHEN d.is_serve_findings = 1
                        AND b.date_in_wip IS NOT NULL
                        AND d.finding_out_actual IS NOT NULL
                        AND b.actual_qty_adj IS NOT NULL
                        AND b.actual_qty_adj > 0
                    THEN ((d.finding_out_actual::date - b.date_in_wip)::integer * b.actual_qty_adj)
                    ELSE 0
                END
            ),
            0
        ) AS sum_weighted_htj_serve_leadtime,
        COALESCE(
            SUM(
                CASE
                    WHEN d.is_serve_findings = 1
                        AND b.date_in_wip IS NOT NULL
                        AND d.finding_out_actual IS NOT NULL
                        AND b.actual_qty_adj IS NOT NULL
                        AND b.actual_qty_adj > 0
                    THEN b.actual_qty_adj
                    ELSE 0
                END
            ),
            0
        ) AS qty_with_htj_serve_leadtime,
        COUNT(
            DISTINCT CASE
                WHEN d.is_serve_casting = 1
                    AND b.date_in_wip IS NOT NULL
                    AND b.casting_date_actual IS NOT NULL
                    AND b.actual_qty_adj IS NOT NULL
                    AND b.actual_qty_adj > 0
                THEN b.order_id
            END
        ) AS order_count_casting_serve_stage,
        COUNT(
            DISTINCT CASE
                WHEN d.is_serve_findings = 1
                    AND b.date_in_wip IS NOT NULL
                    AND d.finding_out_actual IS NOT NULL
                    AND b.actual_qty_adj IS NOT NULL
                    AND b.actual_qty_adj > 0
                THEN b.order_id
            END
        ) AS order_count_htj_serve_stage
    FROM {{ ref('khsx_fact_leadtime_bag') }} b
    LEFT JOIN {{ ref('khsx_dim_bag') }} d
        ON b.bag_key = d.bag_key
    WHERE b.order_id IS NOT NULL
    AND d.is_bag_noi_bo = 'N'  -- Chỉ lấy bag không phải nội bộ
    AND d.packing_date is not null
    GROUP BY b.order_id
),

-- CTE 2: Tính F2L (First to Last) leadtime - cả weighted và non-weighted
-- F2L = Thời gian từ bag đầu tiên đến bag cuối cùng trong mỗi giai đoạn
-- F2L không weighted: Để dùng trực tiếp khi có ngữ cảnh order_id
-- F2L weighted: Để tính weighted average khi aggregate lên cấp cao hơn
f2l_leadtime AS (
    SELECT
        *,
        -- F2L không weighted (để dùng trực tiếp khi có ngữ cảnh order_id)
        CASE 
            WHEN min_planned_date IS NOT NULL AND max_date_in_wip IS NOT NULL
            THEN (max_date_in_wip - min_planned_date)::integer
            ELSE NULL
        END AS po_f2l_plan_leadtime,
        
        CASE 
            WHEN min_date_in_wip IS NOT NULL AND max_casting_date IS NOT NULL
            THEN (max_casting_date - min_date_in_wip)::integer
            ELSE NULL
        END AS po_f2l_tsx_leadtime,
        
        CASE 
            WHEN min_casting_date IS NOT NULL AND max_packing_date IS NOT NULL
            THEN (max_packing_date - min_casting_date)::integer
            ELSE NULL
        END AS po_f2l_xsx_leadtime,
        
        CASE 
            WHEN min_date_in_wip IS NOT NULL AND max_packing_date IS NOT NULL
            THEN (max_packing_date - min_date_in_wip)::integer
            ELSE NULL
        END AS po_f2l_wip_leadtime,
        
        CASE 
            WHEN min_packing_date IS NOT NULL AND max_invoice_date IS NOT NULL
            THEN (max_invoice_date - min_packing_date)::integer
            ELSE NULL
        END AS po_f2l_packing_leadtime,
        
        CASE 
            WHEN min_planned_date IS NOT NULL AND max_packing_date IS NOT NULL
            THEN (max_packing_date - min_planned_date)::integer
            ELSE NULL
        END AS po_f2l_total_leadtime,
        
        CASE 
            WHEN min_planned_date IS NOT NULL AND max_invoice_date IS NOT NULL
            THEN (max_invoice_date - min_planned_date)::integer
            ELSE NULL
        END AS po_f2l_total_leadtime_plan_invoice,
        
        -- Weighted F2L leadtime (F2L × qty) để tính weighted average khi aggregate
        -- Công thức khi aggregate: Weighted Avg F2L = SUM(po_f2l_weighted_*_leadtime) / SUM(po_actual_qty)
        -- Lưu ý: Chỉ tính weighted khi có dates và qty > 0
        CASE 
            WHEN min_planned_date IS NOT NULL 
                AND max_date_in_wip IS NOT NULL 
                AND po_actual_qty > 0
            THEN ((max_date_in_wip - min_planned_date)::integer * po_actual_qty)
            ELSE NULL
        END AS po_f2l_weighted_plan_leadtime,
        CASE 
            WHEN min_date_in_wip IS NOT NULL 
                AND max_casting_date IS NOT NULL 
                AND po_actual_qty > 0
            THEN ((max_casting_date - min_date_in_wip)::integer * po_actual_qty)
            ELSE NULL
        END AS po_f2l_weighted_tsx_leadtime,
        CASE 
            WHEN min_casting_date IS NOT NULL 
                AND max_packing_date IS NOT NULL 
                AND po_actual_qty > 0
            THEN ((max_packing_date - min_casting_date)::integer * po_actual_qty)
            ELSE NULL
        END AS po_f2l_weighted_xsx_leadtime,
        CASE 
            WHEN min_date_in_wip IS NOT NULL 
                AND max_packing_date IS NOT NULL 
                AND po_actual_qty > 0
            THEN ((max_packing_date - min_date_in_wip)::integer * po_actual_qty)
            ELSE NULL
        END AS po_f2l_weighted_wip_leadtime,
        CASE 
            WHEN min_packing_date IS NOT NULL 
                AND max_invoice_date IS NOT NULL 
                AND po_actual_qty > 0
            THEN ((max_invoice_date - min_packing_date)::integer * po_actual_qty)
            ELSE NULL
        END AS po_f2l_weighted_packing_leadtime,
        CASE 
            WHEN min_planned_date IS NOT NULL 
                AND max_packing_date IS NOT NULL 
                AND po_actual_qty > 0
            THEN ((max_packing_date - min_planned_date)::integer * po_actual_qty)
            ELSE NULL
        END AS po_f2l_weighted_total_leadtime,
        CASE 
            WHEN min_planned_date IS NOT NULL 
                AND max_invoice_date IS NOT NULL 
                AND po_actual_qty > 0
            THEN ((max_invoice_date - min_planned_date)::integer * po_actual_qty)
            ELSE NULL
        END AS po_f2l_weighted_total_leadtime_plan_invoice
    FROM bag_aggregation
),

-- CTE 3: Tính Weighted Average leadtime
weighted_avg_leadtime AS (
    SELECT
        f.*,
        s.sum_weighted_casting_serve_leadtime,
        s.qty_with_casting_serve_leadtime,
        s.sum_weighted_htj_serve_leadtime,
        s.qty_with_htj_serve_leadtime,
        s.order_count_casting_serve_stage,
        s.order_count_htj_serve_stage,
        -- Weighted Average Plan Leadtime = SUM(plan_leadtime × qty) / SUM(qty)
        CASE 
            WHEN f.qty_with_plan_leadtime > 0
            THEN f.sum_weighted_plan_leadtime / f.qty_with_plan_leadtime
            ELSE NULL
        END AS po_weighted_avg_plan_leadtime,
        
        -- Weighted Average TSX Leadtime
        CASE 
            WHEN f.qty_with_tsx_leadtime > 0
            THEN f.sum_weighted_tsx_leadtime / f.qty_with_tsx_leadtime
            ELSE NULL
        END AS po_weighted_avg_tsx_leadtime,
        
        -- Weighted Average XSX Leadtime
        CASE 
            WHEN f.qty_with_xsx_leadtime > 0
            THEN f.sum_weighted_xsx_leadtime / f.qty_with_xsx_leadtime
            ELSE NULL
        END AS po_weighted_avg_xsx_leadtime,
        
        -- Weighted Average WIP Leadtime
        CASE 
            WHEN f.qty_with_wip_leadtime > 0
            THEN f.sum_weighted_wip_leadtime / f.qty_with_wip_leadtime
            ELSE NULL
        END AS po_weighted_avg_wip_leadtime,
        
        -- Weighted Average Packing Leadtime
        CASE 
            WHEN f.qty_with_packing_leadtime > 0
            THEN f.sum_weighted_packing_leadtime / f.qty_with_packing_leadtime
            ELSE NULL
        END AS po_weighted_avg_packing_leadtime,
        
        -- Weighted Average Total Leadtime (Plan to Packing)
        CASE 
            WHEN f.qty_with_total_leadtime > 0
            THEN f.sum_weighted_total_leadtime / f.qty_with_total_leadtime
            ELSE NULL
        END AS po_weighted_avg_total_leadtime,
        
        -- Weighted Average Total Leadtime (Plan to Invoice)
        CASE 
            WHEN f.qty_with_total_leadtime_plan_invoice > 0
            THEN f.sum_weighted_total_leadtime_plan_invoice / f.qty_with_total_leadtime_plan_invoice
            ELSE NULL
        END AS po_weighted_avg_total_leadtime_plan_invoice,
        -- Weighted Average Đúc (serve casting)
        CASE
            WHEN s.qty_with_casting_serve_leadtime > 0
            THEN s.sum_weighted_casting_serve_leadtime / s.qty_with_casting_serve_leadtime
            ELSE NULL
        END AS po_weighted_avg_casting_serve_leadtime,
        -- Weighted Average HTJ (serve findings)
        CASE
            WHEN s.qty_with_htj_serve_leadtime > 0
            THEN s.sum_weighted_htj_serve_leadtime / s.qty_with_htj_serve_leadtime
            ELSE NULL
        END AS po_weighted_avg_htj_serve_leadtime
    FROM f2l_leadtime f
    LEFT JOIN serve_stage_aggregation s
        ON f.order_id = s.order_id
),

-- CTE 4: Tính percentiles cho leadtime distribution (từ bag level)
bag_percentiles AS (
    SELECT
        order_id,
        -- Percentiles cho total_leadtime_days
        PERCENTILE_CONT(0.50) WITHIN GROUP (ORDER BY total_leadtime_days) 
            FILTER (WHERE total_leadtime_days IS NOT NULL) AS po_leadtime_p50,
        PERCENTILE_CONT(0.75) WITHIN GROUP (ORDER BY total_leadtime_days) 
            FILTER (WHERE total_leadtime_days IS NOT NULL) AS po_leadtime_p75,
        PERCENTILE_CONT(0.90) WITHIN GROUP (ORDER BY total_leadtime_days) 
            FILTER (WHERE total_leadtime_days IS NOT NULL) AS po_leadtime_p90,
        PERCENTILE_CONT(0.95) WITHIN GROUP (ORDER BY total_leadtime_days) 
            FILTER (WHERE total_leadtime_days IS NOT NULL) AS po_leadtime_p95
    FROM {{ ref('khsx_fact_leadtime_bag') }}
    WHERE total_leadtime_days IS NOT NULL AND order_id IS NOT NULL
    GROUP BY order_id
),

-- CTE 5: Join percentiles với weighted_avg_leadtime
percentiles_calc AS (
    SELECT
        w.*,
        p.po_leadtime_p50,
        p.po_leadtime_p75,
        p.po_leadtime_p90,
        p.po_leadtime_p95
    FROM weighted_avg_leadtime w
    LEFT JOIN bag_percentiles p
        ON w.order_id = p.order_id
)

SELECT
    order_id,
    customer_code,
    min_planned_date,
    min_date_in_wip,
    max_date_in_wip,
    min_casting_date,
    max_casting_date,
    min_packing_date,
    max_packing_date,
    min_invoice_date,
    max_invoice_date,
    -- Date keys để join với dim_date trong Power BI
    planned_date_key,  -- Primary: tháng nhận đơn (để phân tích leadtime theo tháng nhận đơn)
    packing_date_key,  -- Secondary: tháng hoàn thành (để phân tích leadtime theo tháng hoàn thành)
    -- Month-year dimensions (tính từ packing_date_key để dùng trong monthly aggregation)
    TO_CHAR(TO_DATE(packing_date_key::text, 'YYYYMMDD'), 'YYYY-MM') AS month_year,
    CAST(TO_CHAR(TO_DATE(packing_date_key::text, 'YYYYMMDD'), 'YYYYMM') AS INTEGER) AS month_year_key,
    po_actual_qty,
    po_bag_count,
    -- F2L không weighted (để dùng trực tiếp khi có ngữ cảnh order_id)
    po_f2l_plan_leadtime,
    po_f2l_tsx_leadtime,
    po_f2l_xsx_leadtime,
    po_f2l_wip_leadtime,
    po_f2l_packing_leadtime,
    po_f2l_total_leadtime,
    po_f2l_total_leadtime_plan_invoice,
    -- Weighted F2L (để aggregate lên cấp cao hơn: customer, LOP, tháng)
    -- Công thức trong Power BI: SUM(po_f2l_weighted_*_leadtime) / SUM(po_actual_qty)
    po_f2l_weighted_plan_leadtime,
    po_f2l_weighted_tsx_leadtime,
    po_f2l_weighted_xsx_leadtime,
    po_f2l_weighted_wip_leadtime,
    po_f2l_weighted_packing_leadtime,
    po_f2l_weighted_total_leadtime,
    po_f2l_weighted_total_leadtime_plan_invoice,
    -- Weighted Average Leadtime metrics
    po_weighted_avg_plan_leadtime,
    po_weighted_avg_tsx_leadtime,
    po_weighted_avg_xsx_leadtime,
    po_weighted_avg_wip_leadtime,
    po_weighted_avg_packing_leadtime,
    po_weighted_avg_total_leadtime,
    po_weighted_avg_total_leadtime_plan_invoice,
    po_weighted_avg_casting_serve_leadtime,
    po_weighted_avg_htj_serve_leadtime,
    -- Sum weighted leadtimes và qty (để tính weighted average khi aggregate trong Power BI)
    -- Lưu ý: KHÔNG SUM trực tiếp po_weighted_avg_*_leadtime, mà dùng công thức:
    -- Weighted Avg = SUM(sum_weighted_*_leadtime) / SUM(qty_with_*_leadtime)
    sum_weighted_plan_leadtime,
    sum_weighted_tsx_leadtime,
    sum_weighted_xsx_leadtime,
    sum_weighted_wip_leadtime,
    sum_weighted_packing_leadtime,
    sum_weighted_total_leadtime,
    sum_weighted_total_leadtime_plan_invoice,
    qty_with_plan_leadtime,
    qty_with_tsx_leadtime,
    qty_with_xsx_leadtime,
    qty_with_wip_leadtime,
    order_count_plan_stage,
    order_count_tsx_stage,
    order_count_xsx_stage,
    order_count_packing_invoice_stage,
    qty_with_packing_leadtime,
    qty_with_total_leadtime,
    qty_with_total_leadtime_plan_invoice,
    sum_weighted_casting_serve_leadtime,
    qty_with_casting_serve_leadtime,
    sum_weighted_htj_serve_leadtime,
    qty_with_htj_serve_leadtime,
    order_count_casting_serve_stage,
    order_count_htj_serve_stage,
    -- Percentiles
    po_leadtime_p50,
    po_leadtime_p75,
    po_leadtime_p90,
    po_leadtime_p95
FROM percentiles_calc
