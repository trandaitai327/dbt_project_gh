{{ config(
    materialized = 'table',
    indexes = [
        {'columns': ['month_year_key'], 'unique': True, 'type': 'btree'},
        {'columns': ['planned_date_key'], 'type': 'btree'},
        {'columns': ['packing_date_key'], 'type': 'btree'}
    ]
) }}

-- ============================================================
-- MODEL: khsx_fact_leadtime_executive_summary
-- PURPOSE: Executive Summary - Monthly aggregated leadtime metrics
--          Cung cấp KPIs, status, trends, bottleneck analysis cho CEO dashboard
-- ============================================================

WITH
-- CTE 1: Monthly aggregation từ order level
monthly_aggregation AS (
    SELECT
        -- Time dimensions (sử dụng month_year và month_year_key từ khsx_fact_leadtime_order)
        month_year,
        month_year_key,
        MIN(planned_date_key) AS planned_date_key,  -- Representative date key for the month
        MIN(packing_date_key) AS packing_date_key,   -- Representative date key for packing month
        
        -- Aggregated quantities
        COUNT(DISTINCT order_id) AS po_count,
        SUM(po_bag_count) AS bag_count,
        SUM(po_actual_qty) AS total_qty,
        
        -- Sum weighted leadtimes (for weighted average calculation)
        SUM(po_f2l_weighted_total_leadtime) AS sum_f2l_weighted_total_leadtime,
        SUM(sum_weighted_total_leadtime) AS sum_weighted_total_leadtime,
        SUM(qty_with_total_leadtime) AS qty_with_total_leadtime,
        
        -- Sum weighted leadtimes by stage (for bottleneck analysis)
        SUM(po_f2l_weighted_plan_leadtime) AS sum_f2l_weighted_plan_leadtime,
        SUM(po_f2l_weighted_tsx_leadtime) AS sum_f2l_weighted_tsx_leadtime,
        SUM(po_f2l_weighted_xsx_leadtime) AS sum_f2l_weighted_xsx_leadtime,
        SUM(po_f2l_weighted_wip_leadtime) AS sum_f2l_weighted_wip_leadtime,
        SUM(po_f2l_weighted_packing_leadtime) AS sum_f2l_weighted_packing_leadtime,
        
        SUM(sum_weighted_plan_leadtime) AS sum_weighted_plan_leadtime,
        SUM(sum_weighted_tsx_leadtime) AS sum_weighted_tsx_leadtime,
        SUM(sum_weighted_xsx_leadtime) AS sum_weighted_xsx_leadtime,
        SUM(sum_weighted_wip_leadtime) AS sum_weighted_wip_leadtime,
        SUM(sum_weighted_packing_leadtime) AS sum_weighted_packing_leadtime,
        
        SUM(qty_with_plan_leadtime) AS qty_with_plan_leadtime,
        SUM(qty_with_tsx_leadtime) AS qty_with_tsx_leadtime,
        SUM(qty_with_xsx_leadtime) AS qty_with_xsx_leadtime,
        SUM(qty_with_wip_leadtime) AS qty_with_wip_leadtime,
        SUM(qty_with_packing_leadtime) AS qty_with_packing_leadtime,
        
        -- On-time delivery calculation (simplified: based on leadtime vs target)
        -- TODO: Có thể enhance với actual delivery dates nếu có
        SUM(CASE 
            WHEN po_weighted_avg_total_leadtime IS NOT NULL 
                AND po_weighted_avg_total_leadtime <= 15 
            THEN po_actual_qty 
            ELSE 0 
        END) AS qty_on_time
        
    FROM {{ ref('khsx_fact_leadtime_order') }}
    WHERE planned_date_key IS NOT NULL  
        AND packing_date_key IS NOT NULL
        AND month_year_key IS NOT NULL  -- Required for month_year_key calculation
    GROUP BY month_year, month_year_key
),

-- CTE 2: Calculate current metrics
current_metrics AS (
    SELECT
        *,
        -- Weighted Average Total Leadtime
        CASE 
            WHEN qty_with_total_leadtime > 0
            THEN sum_weighted_total_leadtime / qty_with_total_leadtime
            ELSE NULL
        END AS total_leadtime_current,
        
        -- Weighted Average F2L Total Leadtime
        CASE 
            WHEN total_qty > 0
            THEN sum_f2l_weighted_total_leadtime / total_qty
            ELSE NULL
        END AS f2l_leadtime_current,
        
        -- Weighted Average by Stage (for bottleneck analysis)
        CASE 
            WHEN qty_with_plan_leadtime > 0
            THEN sum_weighted_plan_leadtime / qty_with_plan_leadtime
            ELSE NULL
        END AS avg_plan_leadtime,
        
        CASE 
            WHEN qty_with_tsx_leadtime > 0
            THEN sum_weighted_tsx_leadtime / qty_with_tsx_leadtime
            ELSE NULL
        END AS avg_tsx_leadtime,
        
        CASE 
            WHEN qty_with_xsx_leadtime > 0
            THEN sum_weighted_xsx_leadtime / qty_with_xsx_leadtime
            ELSE NULL
        END AS avg_xsx_leadtime,
        
        CASE 
            WHEN qty_with_wip_leadtime > 0
            THEN sum_weighted_wip_leadtime / qty_with_wip_leadtime
            ELSE NULL
        END AS avg_wip_leadtime,
        
        CASE 
            WHEN qty_with_packing_leadtime > 0
            THEN sum_weighted_packing_leadtime / qty_with_packing_leadtime
            ELSE NULL
        END AS avg_packing_leadtime,
        
        -- On-time Delivery Rate
        CASE 
            WHEN total_qty > 0
            THEN (qty_on_time::decimal / total_qty) 
            ELSE NULL
        END AS on_time_delivery_rate_current
        
    FROM monthly_aggregation
),

-- CTE 3: Add targets and calculate status
targets_and_status AS (
    SELECT
        *,
        -- Targets (hardcoded, có thể move to config table)
        15.0 AS total_leadtime_target,
        0.85 AS on_time_delivery_rate_target,  -- 85% = 0.85 (decimal format)
        
        -- Status calculation: On Track (≤95% of target), At Risk (95-100% of target), Off Track (>100% of target)
        -- Logic: Leadtime càng thấp càng tốt
        -- Lưu ý: Phải dùng giá trị trực tiếp (15.0) thay vì alias vì PostgreSQL không cho phép reference alias trong cùng SELECT
        CASE 
            WHEN total_leadtime_current IS NOT NULL
            THEN 
                CASE 
                    WHEN total_leadtime_current <= 15.0 * 0.95 THEN 'On Track'  -- ≤ 14.25 ngày (95% of 15)
                    WHEN total_leadtime_current <= 15.0 THEN 'At Risk'  -- 14.25-15 ngày (95-100% of 15)
                    ELSE 'Off Track'  -- > 15 ngày (>100% of target)
                END
            ELSE NULL
        END AS total_leadtime_status,
        
        -- Status calculation: On Track (≥95% of target), At Risk (80-95% of target), Off Track (<80% of target)
        -- Logic: On-time rate càng cao càng tốt
        -- Lưu ý: Phải dùng giá trị trực tiếp (85.0) thay vì alias
        CASE 
            WHEN on_time_delivery_rate_current IS NOT NULL
            THEN 
                CASE 
                    WHEN on_time_delivery_rate_current >= 0.85 * 0.95 THEN 'On Track'  -- ≥ 80.75% (95% of 85)
                    WHEN on_time_delivery_rate_current >= 0.85 * 0.80 THEN 'At Risk'  -- 68-80.75% (80-95% of 85)
                    ELSE 'Off Track'  -- < 68% (<80% of target)
                END
            ELSE NULL
        END AS on_time_delivery_rate_status
        
    FROM current_metrics
),

-- CTE 4: Calculate trends (MoM, YoY) using window functions
trends_calc AS (
    SELECT
        *,
        -- Month-over-Month (MoM)
        LAG(total_leadtime_current, 1) 
            OVER (ORDER BY month_year_key) AS total_leadtime_last_month,
        LAG(f2l_leadtime_current, 1) 
            OVER (ORDER BY month_year_key) AS f2l_leadtime_last_month,
        LAG(on_time_delivery_rate_current, 1) 
            OVER (ORDER BY month_year_key) AS on_time_delivery_rate_last_month,
        -- Stage-level last month values
        LAG(avg_plan_leadtime, 1)
            OVER (ORDER BY month_year_key) AS avg_plan_leadtime_last_month,
        LAG(avg_tsx_leadtime, 1)
            OVER (ORDER BY month_year_key) AS avg_tsx_leadtime_last_month,
        LAG(avg_xsx_leadtime, 1)
            OVER (ORDER BY month_year_key) AS avg_xsx_leadtime_last_month,
        LAG(avg_packing_leadtime, 1)
            OVER (ORDER BY month_year_key) AS avg_packing_leadtime_last_month,
        
        -- Year-over-Year (YoY)
        LAG(total_leadtime_current, 12) 
            OVER (ORDER BY month_year_key) AS total_leadtime_last_year,
        LAG(f2l_leadtime_current, 12) 
            OVER (ORDER BY month_year_key) AS f2l_leadtime_last_year,
        LAG(on_time_delivery_rate_current, 12) 
            OVER (ORDER BY month_year_key) AS on_time_delivery_rate_last_year,
        
        -- Calculate MoM change
        CASE 
            WHEN total_leadtime_current IS NOT NULL 
                AND LAG(total_leadtime_current, 1) OVER (ORDER BY month_year_key) IS NOT NULL
            THEN total_leadtime_current - LAG(total_leadtime_current, 1) OVER (ORDER BY month_year_key)
            ELSE NULL
        END AS total_leadtime_mom,
        
        CASE 
            WHEN f2l_leadtime_current IS NOT NULL 
                AND LAG(f2l_leadtime_current, 1) OVER (ORDER BY month_year_key) IS NOT NULL
            THEN f2l_leadtime_current - LAG(f2l_leadtime_current, 1) OVER (ORDER BY month_year_key)
            ELSE NULL
        END AS f2l_leadtime_mom,
        
        CASE 
            WHEN on_time_delivery_rate_current IS NOT NULL 
                AND LAG(on_time_delivery_rate_current, 1) OVER (ORDER BY month_year_key) IS NOT NULL
            THEN on_time_delivery_rate_current - LAG(on_time_delivery_rate_current, 1) OVER (ORDER BY month_year_key)
            ELSE NULL
        END AS on_time_delivery_rate_mom,
        
        -- Stage-level MoM change
        CASE 
            WHEN avg_plan_leadtime IS NOT NULL
                AND LAG(avg_plan_leadtime, 1) OVER (ORDER BY month_year_key) IS NOT NULL
            THEN avg_plan_leadtime - LAG(avg_plan_leadtime, 1) OVER (ORDER BY month_year_key)
            ELSE NULL
        END AS avg_plan_leadtime_mom,
        
        CASE 
            WHEN avg_tsx_leadtime IS NOT NULL
                AND LAG(avg_tsx_leadtime, 1) OVER (ORDER BY month_year_key) IS NOT NULL
            THEN avg_tsx_leadtime - LAG(avg_tsx_leadtime, 1) OVER (ORDER BY month_year_key)
            ELSE NULL
        END AS avg_tsx_leadtime_mom,
        
        CASE 
            WHEN avg_xsx_leadtime IS NOT NULL
                AND LAG(avg_xsx_leadtime, 1) OVER (ORDER BY month_year_key) IS NOT NULL
            THEN avg_xsx_leadtime - LAG(avg_xsx_leadtime, 1) OVER (ORDER BY month_year_key)
            ELSE NULL
        END AS avg_xsx_leadtime_mom,
        
        CASE 
            WHEN avg_packing_leadtime IS NOT NULL
                AND LAG(avg_packing_leadtime, 1) OVER (ORDER BY month_year_key) IS NOT NULL
            THEN avg_packing_leadtime - LAG(avg_packing_leadtime, 1) OVER (ORDER BY month_year_key)
            ELSE NULL
        END AS avg_packing_leadtime_mom,
        
        -- Calculate YoY change (Absolute change - giá trị tuyệt đối)
        -- total_leadtime_yoy: Số ngày thay đổi (dương = tăng, âm = giảm)
        -- f2l_leadtime_yoy: Số ngày thay đổi (dương = tăng, âm = giảm)
        -- on_time_delivery_rate_yoy: Số % thay đổi (dương = tăng, âm = giảm)
        CASE 
            WHEN total_leadtime_current IS NOT NULL 
                AND LAG(total_leadtime_current, 12) OVER (ORDER BY month_year_key) IS NOT NULL
            THEN total_leadtime_current - LAG(total_leadtime_current, 12) OVER (ORDER BY month_year_key)
            ELSE NULL
        END AS total_leadtime_yoy,
        
        CASE 
            WHEN f2l_leadtime_current IS NOT NULL 
                AND LAG(f2l_leadtime_current, 12) OVER (ORDER BY month_year_key) IS NOT NULL
            THEN f2l_leadtime_current - LAG(f2l_leadtime_current, 12) OVER (ORDER BY month_year_key)
            ELSE NULL
        END AS f2l_leadtime_yoy,
        
        CASE 
            WHEN on_time_delivery_rate_current IS NOT NULL 
                AND LAG(on_time_delivery_rate_current, 12) OVER (ORDER BY month_year_key) IS NOT NULL
            THEN on_time_delivery_rate_current - LAG(on_time_delivery_rate_current, 12) OVER (ORDER BY month_year_key)
            ELSE NULL
        END AS on_time_delivery_rate_yoy,
        
        -- Calculate YoY change (Relative change - giá trị tương đối, %)
        -- total_leadtime_yoy_pct: % thay đổi so với năm trước
        -- f2l_leadtime_yoy_pct: % thay đổi so với năm trước
        -- on_time_delivery_rate_yoy_pct: % thay đổi so với năm trước
        CASE 
            WHEN total_leadtime_current IS NOT NULL 
                AND LAG(total_leadtime_current, 12) OVER (ORDER BY month_year_key) IS NOT NULL
                AND LAG(total_leadtime_current, 12) OVER (ORDER BY month_year_key) > 0
            THEN ((total_leadtime_current - LAG(total_leadtime_current, 12) OVER (ORDER BY month_year_key)) 
                  / LAG(total_leadtime_current, 12) OVER (ORDER BY month_year_key))
            ELSE NULL
        END AS total_leadtime_yoy_pct,
        
        CASE 
            WHEN f2l_leadtime_current IS NOT NULL 
                AND LAG(f2l_leadtime_current, 12) OVER (ORDER BY month_year_key) IS NOT NULL
                AND LAG(f2l_leadtime_current, 12) OVER (ORDER BY month_year_key) > 0
            THEN ((f2l_leadtime_current - LAG(f2l_leadtime_current, 12) OVER (ORDER BY month_year_key)) 
                  / LAG(f2l_leadtime_current, 12) OVER (ORDER BY month_year_key))
            ELSE NULL
        END AS f2l_leadtime_yoy_pct,
        
        CASE 
            WHEN on_time_delivery_rate_current IS NOT NULL 
                AND LAG(on_time_delivery_rate_current, 12) OVER (ORDER BY month_year_key) IS NOT NULL
                AND LAG(on_time_delivery_rate_current, 12) OVER (ORDER BY month_year_key) > 0
            THEN ((on_time_delivery_rate_current - LAG(on_time_delivery_rate_current, 12) OVER (ORDER BY month_year_key)) 
                  / LAG(on_time_delivery_rate_current, 12) OVER (ORDER BY month_year_key))
            ELSE NULL
        END AS on_time_delivery_rate_yoy_pct
        
    FROM targets_and_status
),

-- CTE 5: Determine trend direction
trend_direction AS (
    SELECT
        *,
        -- Trend direction dựa trên MoM (Month-over-Month) change
        -- Giá trị mốc là ABSOLUTE (tuyệt đối):
        -- - total_leadtime_mom: 0.5 ngày (absolute change)
        -- - on_time_delivery_rate_mom: 1.0% (absolute change)
        -- Lưu ý: Có thể điều chỉnh thresholds này tùy vào business requirements
        CASE 
            WHEN total_leadtime_mom IS NOT NULL
            THEN 
                CASE 
                    WHEN total_leadtime_mom < -0.5 THEN 'Improving'  -- Giảm > 0.5 ngày (absolute)
                    WHEN total_leadtime_mom > 0.5 THEN 'Declining'  -- Tăng > 0.5 ngày (absolute)
                    ELSE 'Stable'  -- Thay đổi trong khoảng -0.5 đến +0.5 ngày
                END
            ELSE NULL
        END AS total_leadtime_trend,
        
        CASE 
            WHEN f2l_leadtime_mom IS NOT NULL
            THEN 
                CASE 
                    WHEN f2l_leadtime_mom < -0.5 THEN 'Improving'  -- Giảm > 0.5 ngày (absolute)
                    WHEN f2l_leadtime_mom > 0.5 THEN 'Declining'  -- Tăng > 0.5 ngày (absolute)
                    ELSE 'Stable'  -- Thay đổi trong khoảng -0.5 đến +0.5 ngày
                END
            ELSE NULL
        END AS f2l_leadtime_trend,
        
        CASE 
            WHEN on_time_delivery_rate_mom IS NOT NULL
            THEN 
                CASE 
                    WHEN on_time_delivery_rate_mom > 0.01 THEN 'Improving'  -- Tăng > 1.0% (absolute) - Rate tăng = tốt hơn
                    WHEN on_time_delivery_rate_mom < -0.01 THEN 'Declining'  -- Giảm > 1.0% (absolute) - Rate giảm = xấu hơn
                    ELSE 'Stable'  -- Thay đổi trong khoảng -1.0% đến +1.0%
                END
            ELSE NULL
        END AS on_time_delivery_rate_trend
        
    FROM trends_calc
),

-- CTE 6: Identify bottleneck stage
bottleneck_analysis AS (
    SELECT
        *,
        -- Find bottleneck: stage with highest leadtime
        CASE 
            WHEN COALESCE(avg_xsx_leadtime, 0) >= GREATEST(
                COALESCE(avg_plan_leadtime, 0),
                COALESCE(avg_tsx_leadtime, 0),
                COALESCE(avg_xsx_leadtime, 0),
                COALESCE(avg_packing_leadtime, 0)
            ) THEN 'XSX'
            WHEN COALESCE(avg_tsx_leadtime, 0) >= GREATEST(
                COALESCE(avg_plan_leadtime, 0),
                COALESCE(avg_tsx_leadtime, 0),
                COALESCE(avg_packing_leadtime, 0)
            ) THEN 'TSX'
            WHEN COALESCE(avg_plan_leadtime, 0) >= COALESCE(avg_packing_leadtime, 0)
            THEN 'Plan'
            ELSE 'Packing'
        END AS bottleneck_stage,
        
        -- Bottleneck leadtime
        GREATEST(
            COALESCE(avg_plan_leadtime, 0),
            COALESCE(avg_tsx_leadtime, 0),
            COALESCE(avg_xsx_leadtime, 0),
            COALESCE(avg_packing_leadtime, 0)
        ) AS bottleneck_leadtime,
        
        -- Bottleneck change MoM (simplified: compare current bottleneck with last month)
        LAG(
            GREATEST(
                COALESCE(avg_plan_leadtime, 0),
                COALESCE(avg_tsx_leadtime, 0),
                COALESCE(avg_xsx_leadtime, 0),
                COALESCE(avg_packing_leadtime, 0)
            ),
            1
        ) OVER (ORDER BY month_year_key) AS bottleneck_leadtime_last_month
        
    FROM trend_direction
),

-- CTE 7: Calculate bottleneck change and generate alerts
final_calc AS (
    SELECT
        *,
        -- Bottleneck change MoM
        CASE 
            WHEN bottleneck_leadtime IS NOT NULL 
                AND bottleneck_leadtime_last_month IS NOT NULL
            THEN bottleneck_leadtime - bottleneck_leadtime_last_month
            ELSE NULL
        END AS bottleneck_change_mom,
        
        -- Alerts
        CASE 
            WHEN total_leadtime_current > 20 THEN TRUE
            ELSE FALSE
        END AS alert_high_leadtime,
        
        CASE 
            WHEN on_time_delivery_rate_current < 0.80 THEN TRUE  -- 80% = 0.80 (decimal format)
            ELSE FALSE
        END AS alert_low_on_time_rate,
        
        -- Alert: Bottleneck changed significantly (> 2 days)
        -- Lưu ý: Phải tính toán trực tiếp thay vì dùng alias bottleneck_change_mom
        CASE 
            WHEN bottleneck_leadtime IS NOT NULL 
                AND bottleneck_leadtime_last_month IS NOT NULL
                AND ABS(bottleneck_leadtime - bottleneck_leadtime_last_month) > 2
            THEN TRUE
            ELSE FALSE
        END AS alert_bottleneck_change
        
    FROM bottleneck_analysis
)

SELECT
    month_year_key,
    month_year,
    planned_date_key,
    packing_date_key,
    -- Counts
    po_count,
    bag_count,
    total_qty,
    -- Total Leadtime Metrics
    total_leadtime_current,
    total_leadtime_target,
    total_leadtime_status,
    total_leadtime_mom,
    total_leadtime_yoy,  -- Absolute change (ngày): current - last_year
    total_leadtime_yoy_pct,  -- Relative change (%): ((current - last_year) / last_year) 
    total_leadtime_trend,
    total_leadtime_last_month,
    total_leadtime_last_year,
    -- F2L Leadtime Metrics
    f2l_leadtime_current,
    f2l_leadtime_mom,
    f2l_leadtime_yoy,  -- Absolute change (ngày): current - last_year
    f2l_leadtime_yoy_pct,  -- Relative change (%): ((current - last_year) / last_year)
    f2l_leadtime_trend,
    f2l_leadtime_last_month,
    f2l_leadtime_last_year,
    -- On-time Delivery Rate Metrics
    on_time_delivery_rate_current,
    on_time_delivery_rate_target,
    on_time_delivery_rate_status,
    on_time_delivery_rate_mom,
    on_time_delivery_rate_yoy,  -- Absolute change (%): current - last_year
    on_time_delivery_rate_yoy_pct,  -- Relative change (%): ((current - last_year) / last_year)
    on_time_delivery_rate_trend,
    on_time_delivery_rate_last_month,
    on_time_delivery_rate_last_year,
    -- Stage-level Leadtimes (for detailed analysis)
    avg_plan_leadtime,
    avg_tsx_leadtime,
    avg_xsx_leadtime,
    avg_wip_leadtime,
    avg_packing_leadtime,
    -- Stage-level MoM and last month values
    avg_plan_leadtime_mom,
    avg_tsx_leadtime_mom,
    avg_xsx_leadtime_mom,
    avg_packing_leadtime_mom,
    avg_plan_leadtime_last_month,
    avg_tsx_leadtime_last_month,
    avg_xsx_leadtime_last_month,
    avg_packing_leadtime_last_month,
    -- Bottleneck Analysis
    bottleneck_stage,
    bottleneck_leadtime,
    bottleneck_change_mom,
    bottleneck_leadtime_last_month,
    -- Alerts
    alert_high_leadtime,
    alert_low_on_time_rate,
    alert_bottleneck_change
FROM final_calc
ORDER BY month_year_key DESC
