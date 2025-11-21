{{ config(
    materialized = 'table'
) }}

-- ============================================================
-- MODEL: fact_sales_order
-- PURPOSE: Build fact table from staging and dimension models
-- ============================================================

WITH
-- Chuẩn hóa dữ liệu (cleaning, casting, rename)
src_order_detail AS (
    SELECT
        *,
        (qty_adj - qty_cancelled_adj) as actual_qty_adj,
        -- wc_name_adj
        CASE
            WHEN wc_name LIKE '%Waiting Serve Metal%' THEN 'Waiting Serve Metal'
            WHEN wc_name LIKE '%Waiting Casting tree%' THEN 'Waiting Casting tree'
            ELSE wc_name
        END AS wc_name_adj,
        -- is_bag_noi_bo
        CASE 
            WHEN UPPER(TRIM(bag_number)) LIKE '%B%' THEN 'Y'
            ELSE 'N'
        END AS is_bag_noi_bo,
        (DATE_PART('year', planned_date) - DATE_PART('year', invoice_date)) * 12 + (DATE_PART('month', planned_date) - DATE_PART('month', invoice_date)) AS plan_to_invoice_month_diff,
        (invoice_date - planned_date) AS plan_to_invoice_day_diff


    FROM {{ ref('khsx_stg_orderdetail') }}
    WHERE bag_number is not null
),

joined_wc_tien_do AS (
    SELECT
        l.*,
        r.step,
        r.wc_name_group,
        -- trang_thai
        CASE 
            WHEN l.qty_cancelled > 0 THEN '6.Cancel'
            WHEN l.invoice_date is not null THEN '5. Đã suất Invoice'
            WHEN r.step is null THEN '0.Chưa vào SX'
            ELSE r.step
        END AS bag_status
    FROM src_order_detail l
    JOIN {{ ref('khsx_wc_quan_ly_tien_do') }} r 
    ON l.wc_name_adj = r.wc_name_adj
),

update_wc_name_group AS (
    SELECT 
        *,
        CASE 
            WHEN bag_status = '5. Đã suất Invoice' THEN 'INVOICE'
            ELSE wc_name_group
        END AS  wc_name_group_adj
    FROM joined_wc_tien_do
),
-- Join với dimension/fact để lookup key
joined_customer AS (
    SELECT
        l.*,
        r.sales_order_line_key
    FROM update_wc_name_group l
    LEFT JOIN {{ ref('khsx_dim_sales_order') }} r
        ON l.customer_order_id = r.customer_order_id
        AND l.customer_order_line = r.customer_order_line
),

joined_order AS (
    SELECT
        l.*,
        r.order_key
    FROM joined_customer l
    LEFT JOIN {{ ref('khsx_stg_orderheader') }} r
        ON l.order_id = r.order_id
),

joined_item AS (
    SELECT
        l.*,
        r.item_key
    FROM joined_order l
    LEFT JOIN {{ ref('khsx_dim_tblitem') }} r
        ON l.item_no = r.item_no
),

--  joined_min_max_date_in AS (
--     SELECT 
--         l.*,
--         r.min_date_in,
--         r.max_date_in
--     FROM joined_item l
--     LEFT JOIN (
--         SELECT 
--             bag_number,
--             MIN(date_in) AS min_date_in,
--             MAX(date_in) AS max_date_in
--         FROM {{ ref('khsx_stg_baghistory') }}  
--         GROUP BY bag_number
--     ) r ON l.bag_number = r.bag_number
-- ),

joined_finish_gap_date AS ( 
    SELECT
        l.*,
        r.finish_gap_date
    FROM joined_item l
    JOIN {{ ref('khsx_stg_wc_name_group_sort') }} r 
    ON l.wc_name_group_adj = r.wc_name_group_adj

)
,
-- add_trang_thai_tien_do as (
--     select 
--         *,
--         case
--             when wc_name_group_adj = '2. PREPARATION' then
--                 case 
--                     when start_date = max_date_in then '2.Đúng hạn'
--                     when start_date > max_date_in then '1.Sớm'
--                     else '3.Trễ hạn'
--                 end

--             when wc_name_group_adj = '3. WAX' then
--                 case 
--                     when sync_date_target - interval '4 day' = max_date_in then '2.Đúng hạn'
--                     when sync_date_target - interval '4 day' > max_date_in then '1.Sớm'
--                     else '3.Trễ hạn'
--                 end

--             when wc_name_group_adj = '4. WAX SETTING' then
--                 case 
--                     when sync_date_target - interval '3 day' = max_date_in then '2.Đúng hạn'
--                     when sync_date_target - interval '3 day' > max_date_in then '1.Sớm'
--                     else '3.Trễ hạn'
--                 end

--             when wc_name_group_adj = '6. CASTING' then
--                 case 
--                     when sync_date_target - interval '1 day' = max_date_in then '2.Đúng hạn'
--                     when sync_date_target - interval '1 day' > max_date_in then '1.Sớm'
--                     else '3.Trễ hạn'
--                 end

--             when wc_name_group_adj in ('5. ORDER MF', '7. SYNC') then
--                 case 
--                     when sync_date_target = max_date_in then '2.Đúng hạn'
--                     when sync_date_target > max_date_in then '1.Sớm'
--                     else '3.Trễ hạn'
--                 end

--             when wc_name_group_adj in ('1. PLAN', '15. ISSUES') then 'Plan/Issue'

--             else 
--                 case 
--                     when finish_date - (coalesce(finish_gap_date::int, 0) * interval '1 day') = max_date_in then '2.Đúng hạn'
--                     when finish_date - (coalesce(finish_gap_date::int, 0) * interval '1 day') > max_date_in then '1.Sớm'
--                     else '3.Trễ hạn'
--                 end
--         end as trang_thai_tien_do_wc
--     from joined_finish_gap_date
-- ),

add_department AS (
    SELECT
        l.*,
        r.department_name
    FROM joined_finish_gap_date l 
    LEFT JOIN {{ref("khsx_stg_bag_department")}} r
    ON l.bag_number = r.bag_number 
),

dept_productivity AS (
    SELECT
        l.*,
        r.total_gio_lam_cua_to
    FROM add_department l
    LEFT JOIN {{ ref("khsx_fact_productivity_department") }} r
        ON l.department_name = r.department_name
        AND r.efficiency_date = (current_date - interval '7 day')::date
),

add_total_std_time AS (
    SELECT 
        l. *,
        r.total_std_time * l.actual_qty_adj AS bag_std_time
    FROM dept_productivity l 
    LEFT JOIN {{ ref("khsx_fact_mpdope_itemno") }} r
    ON l.item_no = r.item_no

),
add_missing_times AS (
    SELECT 
        --l. *,
        l.*
        --sum(r.is_findings) as count_findings_missing,
        --sum(r.is_stones) as count_stones_missing
    FROM add_total_std_time l 
    LEFT JOIN {{ ref("khsx_stg_tblBagMissingComp") }} r
    ON l.bag_number = r.bag_number

),
-- Chuẩn bị field final (format date key, tạo surrogate key)
final_prepared AS (
    SELECT
        --ROW_NUMBER() OVER (ORDER BY bag_number) as bag_key,
        {{ dbt_utils.generate_surrogate_key(['bag_number'])}} AS bag_key,
        CAST(TO_CHAR(packing_date, 'YYYYMMDD') AS INT) AS packing_date_key,
        CAST(TO_CHAR(invoice_date, 'YYYYMMDD') AS INT) AS invoice_date_key,
        CAST(TO_CHAR(planned_date, 'YYYYMMDD') AS INT) AS planned_date_key,
        CAST(TO_CHAR(finish_date, 'YYYYMMDD') AS INT) AS finish_date_key,
        CAST(TO_CHAR(sync_date_target, 'YYYYMMDD') AS INT) AS sync_date_target_key,
        *
    FROM add_total_std_time
),
date_in_wip AS (
    SELECT 
        fp.bag_number,
        MIN(
            CASE
                WHEN bh.wc_name_adj IN ('Waiting Order MF', 'Wax', 'Order MF', 'Wax injection', 'Wax setting')  -- đổi fp sang bh
                THEN bh.date_in 
            END
        ) AS waiting_order_mf_date,
        MIN(
            CASE 
                WHEN bh.wc_name_adj = 'Planning' 
                THEN bh.date_out
            END
        ) AS after_planout_date
    FROM {{ ref('khsx_stg_baghistory') }} bh
    LEFT JOIN final_prepared fp 
        ON fp.bag_number = bh.bag_number
    GROUP BY 
        fp.bag_number
),
final_bag_with_prodtime AS (
    SELECT
        fp.*,
        -- Ngày bắt đầu vào WIP (ưu tiên waiting_order_mf_date, fallback after_planout_date)
        COALESCE(dw.waiting_order_mf_date, dw.after_planout_date) AS date_in_wip,

        -- Production duration (in days - integer)
        CASE 
            WHEN COALESCE(dw.waiting_order_mf_date, dw.after_planout_date) IS NULL THEN NULL
            ELSE EXTRACT(DAY FROM (CURRENT_DATE - COALESCE(dw.waiting_order_mf_date, dw.after_planout_date)))
        END AS production_duration_days,

        --dw.waiting_order_mf_date,
        --dw.after_planout_date,
        CASE
        WHEN fp.plan_to_invoice_month_diff IS NULL THEN ''
        WHEN fp.plan_to_invoice_month_diff <= -4 THEN 'e. > M-3'
        WHEN fp.plan_to_invoice_month_diff <= -3 THEN 'd. M-3'
        WHEN fp.plan_to_invoice_month_diff <= -2 THEN 'c. M-2'
        WHEN fp.plan_to_invoice_month_diff <= -1 THEN 'b. M-1'
        ELSE 'a.M'  -- 18/11/2025 - CHỊ NHUNG CHECK: có case InvoiceDate/PlanedDate blank thì trả về fp.plan_to_invoice_month_diff blank 
        -- nên rơi vào case ELSE 'a.M'
        -- ĐỀ xuất: WHEN fp.plan_to_invoice_month_diff is null THEN ''
    END AS invoice_timing_category


    FROM final_prepared fp
    LEFT JOIN date_in_wip dw 
        ON fp.bag_number = dw.bag_number
)

SELECT * FROM final_bag_with_prodtime