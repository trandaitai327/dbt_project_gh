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
        (qty - qty_cancelled) as actual_qty,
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
        (DATE_PART('year', planned_date) - DATE_PART('year', packing_date)) * 12 + (DATE_PART('month', planned_date) - DATE_PART('month', packing_date)) AS plan_to_packing_month_diff,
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
            WHEN l.qty_cancelled > 0 THEN '6. Cancel'
            WHEN l.invoice_date is not null THEN '5. Đã suất Invoice'
            WHEN r.step is null THEN '0. NAN'
            ELSE r.step
        END AS bag_status,
        r.bom_wc_name  -- dùng để join với các bảng khác
    FROM src_order_detail l
    LEFT JOIN {{ ref('khsx_wc_quan_ly_tien_do') }} r 
    ON UPPER(l.wc_name_adj) = UPPER(r.wc_name_adj)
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
        r.sales_order_line_key,
        r.customer_date::date as customer_date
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

baghistory_agg as (
    select
        bag_number,
        MIN(date_in) AS min_date_in,
        MAX(date_in) AS max_date_in,
        MAX(date_out) AS max_date_out,
        -- Lấy date_out lớn nhất của từng công đoạn
        -- max(case when wc_name_adj = 'Order MF' then date_out end)        as dt_order_mf,
        -- max(case when wc_name_adj = 'Serve Metal' then date_out end)     as dt_serve_metal,
        -- max(case when wc_name_adj = 'Serve Findings' then date_out end)  as dt_serve_findings,
        max(
            case
                when wc_name_adj = 'Order MF' then 1
                else 0
            end
        ) as is_order_mf,

        max(case when wc_name_adj = 'Serve Findings' then date_out end)        as max_dt_finding_out,
        min(case when wc_name_adj = 'Serve Findings' then date_in end)        as min_dt_finding_in,

        min(case when wc_name_adj = 'Cut carot' then date_out end)        as min_dt_cut_carot_out,
        min(case when wc_name_adj = 'Serve Metal' then date_in end)        as min_dt_serve_metal_in,

        min(case when wc_name_adj ilike '%waiting casting%' then date_in end)        as min_dt_waiting_casting,
        max(case when wc_name_adj = 'Polishing' then date_out end)        as max_dt_polishing,
        
        -- Lấy số lần vào wc issue
        coalesce(max(case when wc_name_adj = 'Information' then cnt_bag_wc end), 0)   as count_information,
        coalesce(max(case when wc_name_adj = 'Adjust mould' then cnt_bag_wc end), 0)   as count_adjust_mould,
        coalesce(max(case when wc_name_adj = 'Recasting' then cnt_bag_wc end), 0)   as count_recasting


    FROM {{ ref('khsx_stg_baghistory') }}  
    group by bag_number
),

 joined_min_max_date_in AS (
    SELECT 
        l.*,
        r.min_date_in,
        r.max_date_in,
        r.max_date_out,
        r.min_dt_finding_in::date as finding_in_actual,
        r.max_dt_finding_out::date as finding_out_actual,
        coalesce(r.min_dt_cut_carot_out::date, r.min_dt_serve_metal_in::date) as casting_date_actual,
        case
            when 
                r.min_dt_cut_carot_out is null 
                and  r.min_dt_serve_metal_in is null 
                and r.min_dt_finding_in is not null
            then 1
            else 0
        end as not_casting,

        r.count_information,
        r.count_adjust_mould,
        r.count_recasting,
        r.is_order_mf,

        -- tsx out
        case
            when 
                r.min_dt_waiting_casting is not null
            then l.actual_qty_adj
            else 0

        end as qty_adj_tsx_out,
        -- sx out
        case
            when 
                r.max_dt_polishing is not null
            then l.actual_qty_adj
            else 0
        end as qty_adj_xsx_out,
        CAST(TO_CHAR(r.min_dt_waiting_casting, 'YYYYMMDD') AS INT) AS waiting_casting_date_key,
        CAST(TO_CHAR(r.max_dt_polishing, 'YYYYMMDD') AS INT) AS polishing_date_key
    FROM joined_item l
    LEFT JOIN baghistory_agg r ON l.bag_number = r.bag_number
),

add_is_current_wc_name_out AS (
    SELECT 
        *,
        (max_date_out > max_date_in)::int as is_wc_out,
        -- sync HTJ
        CASE 
            WHEN finding_in_actual IS NULL THEN 'Chưa Sync' --4
            -- WHEN finding_in_actual IS NULL AND current_date > sync_date_target THEN 'Chưa Sync - Trễ' --1
            -- WHEN finding_in_actual IS NULL AND current_date <= sync_date_target THEN 'Chưa Sync - Chưa tới hạn' --5
            WHEN finding_in_actual <= sync_date_target  AND coalesce(finding_out_actual, current_date) > sync_date_target THEN 'Finding - Trễ' --1
            WHEN finding_in_actual <= sync_date_target  AND coalesce(finding_out_actual, current_date) <= sync_date_target THEN 'Finding - Đúng hạn' --3
            WHEN finding_in_actual > sync_date_target THEN 'SX - Trễ' --2
            ELSE 'NAN'
        END AS sync_status,
        -- Đúc
        CASE
            WHEN casting_date_actual IS NULL AND current_date > casting_date_target + 2 THEN 'Chưa Đúc - Trễ nghiêm trọng' --1
            WHEN casting_date_actual IS NULL AND current_date > casting_date_target THEN 'Chưa Đúc - Trễ' --1
            WHEN casting_date_actual IS NULL AND current_date <= casting_date_target THEN 'Chưa Đúc - Chưa tới hạn' --4
            WHEN casting_date_actual <= casting_date_target + 1 THEN 'Đúc - Đúng hạn'  --3
            WHEN casting_date_actual > casting_date_target + 2 THEN 'Đúc - Trễ nghiêm trọng'  --2
            WHEN casting_date_actual > casting_date_target THEN 'Đúc - Trễ'  --2
            ELSE 'NAN'  -- casting_date_target is null
        END AS casting_status
    FROM joined_min_max_date_in 
),

joined_finish_gap_date AS ( 
    SELECT
        l.*,
        r.finish_gap_date
    FROM add_is_current_wc_name_out l
    LEFT JOIN {{ ref('khsx_stg_wc_name_group_sort') }} r 
    ON l.wc_name_group_adj = r.wc_name_group_adj

)
,

add_trang_thai_tien_do as (
    select 
        *,
        case
            when wc_name_group_adj = '2. PREPARATION' then
                case 
                    when casting_date_target > current_date + 4 then '1.Sớm'
                    when casting_date_target <= current_date + 2 then '3.Trễ hạn'
                    else '2.Đúng hạn'
                end

            when wc_name_group_adj = '3. WAX' then
                case 
                    when casting_date_target > current_date + 3 then '1.Sớm'
                    when casting_date_target <= current_date + 1 then '3.Trễ hạn'
                    else '2.Đúng hạn'
                end

            when wc_name_group_adj = '3.1 WAX SET' then
                case 
                    when casting_date_target > current_date + 3 then '1.Sớm'
                    when casting_date_target <= current_date + 1 then '3.Trễ hạn'
                    else '2.Đúng hạn'
                end

            when wc_name_group_adj = '6. CASTING' then
                case 
                    when casting_date_target > current_date + 2 then '1.Sớm'
                    when casting_date_target < current_date then '3.Trễ hạn'
                    else '2.Đúng hạn'
                end


            when wc_name_group_adj in ('5. ORDER MF', '7. SYNC 2') then
                case 
                    when sync_date_target > current_date + 2 then '1.Sớm'
                    when sync_date_target < current_date then '3.Trễ hạn'
                    else '2.Đúng hạn'
                end

            when wc_name_group_adj in ('7. SYNC 1', '6.1 SPRUE') then
                case 
                    when finish_date > current_date + 7 then '1.Sớm'
                    when finish_date <= current_date + 5 then '3.Trễ hạn'
                    else '2.Đúng hạn'
                end

            when wc_name_group_adj in ('8. FILLING', '9. CST') then
                case 
                    when finish_date > current_date + 6 then '1.Sớm'
                    when finish_date <= current_date + 4 then '3.Trễ hạn'
                    else '2.Đúng hạn'
                end

            when wc_name_group_adj in ('10. DIA CUT', '11. SETTING') then
                case 
                    when finish_date > current_date + 5 then '1.Sớm'
                    when finish_date <= current_date + 3 then '3.Trễ hạn'
                    else '2.Đúng hạn'
                end

            when wc_name_group_adj = '12. ASSEMBLING' then
                case 
                    when finish_date > current_date + 4 then '1.Sớm'
                    when finish_date <= current_date + 2 then '3.Trễ hạn'
                    else '2.Đúng hạn'
                end

            when wc_name_group_adj in ('13. POLISHING') then
                case 
                    when finish_date > current_date + 3 then '1.Sớm'
                    when finish_date <= current_date + 1 then '3.Trễ hạn'
                    else '2.Đúng hạn'
                end
            when wc_name_group_adj in ('14. FINISHING') then
                case 
                    when finish_date > current_date + 2 then '1.Sớm'
                    when finish_date <= current_date then '3.Trễ hạn'
                    else '2.Đúng hạn'
                end
            when wc_name_group_adj in ('16. PACKING') then
                case 
                    when finish_date > current_date then '1.Sớm'
                    when finish_date < current_date then '3.Trễ hạn'
                    else '2.Đúng hạn'
                end
            when wc_name_group_adj in ('1. PLAN', '15. ISSUES') then 'Plan/Issue'

            else 
                'NAN'

        end as trang_thai_tien_do_wc
    from joined_finish_gap_date
),

add_department AS (
    SELECT
        l.*,
        coalesce(r.department_name, l.line_name) as department_name
    FROM add_trang_thai_tien_do l 
    LEFT JOIN {{ref("khsx_stg_bag_department")}} r
    ON l.bag_number = r.bag_number 
),

add_department_wax AS (
    SELECT
        l.*,
        coalesce(r.department_name, l.line_wax) as department_name_wax
    FROM add_department l 
    LEFT JOIN {{ref("khsx_stg_bag_department_wax")}} r
    ON l.bag_number = r.bag_number 
),

-- Tính toán trực tiếp từ fact_productivity để tránh circular dependency với khsx_fact_productivity_department
dept_productivity_calc AS (
    SELECT
        department_name,
        efficiency_date,
        sum(total_targettime) as total_gio_lam_cua_to
    FROM {{ ref('fact_productivity') }}
    WHERE efficiency = 'TÍNH NĂNG SUẤT'
        AND is_leader = 0
        AND efficiency_date = (current_date - interval '6 days')::date
    GROUP BY department_name, efficiency_date
),

dept_productivity AS (
    SELECT
        l.*,
        r.total_gio_lam_cua_to
    FROM add_department_wax l
    LEFT JOIN dept_productivity_calc r
        ON l.department_name = r.department_name
),

add_total_std_time AS (
    SELECT 
        l.*,
        r.is_serve_casting,
        r.is_serve_findings
    FROM dept_productivity l 
    LEFT JOIN {{ ref("khsx_fact_mpdope_itemno") }} r
    ON l.item_no = r.item_no
),

-- Join với model khsx_dim_bag_std_time_quy_doi để lấy std_time đã quy đổi
-- Model này đã tính toán tất cả wc và quy đổi, giúp khsx_dim_bag không tăng số dòng
add_std_time_with_multiplier AS (
    SELECT 
        l.*,
        -- bag_std_time: tổng tất cả wc đã quy đổi (từ model khsx_dim_bag_std_time_quy_doi)
        COALESCE(s.bag_std_time_total, 0) * l.actual_qty AS bag_std_time,
        -- Chỉ lấy remain/pass cho wc hiện tại (bom_wc_name)
        CASE
            WHEN l.is_wc_out = 1 THEN 
                (COALESCE(s.remain_std_time_quy_doi, 0) - COALESCE(s.std_time_quy_doi, 0)) * l.actual_qty
            ELSE 
                COALESCE(s.remain_std_time_quy_doi, 0) * l.actual_qty
        END AS bag_remain_std_time,
        CASE
            WHEN l.is_wc_out = 1 THEN 
                COALESCE(s.pass_std_time_quy_doi, 0) * l.actual_qty
            ELSE 
                (COALESCE(s.pass_std_time_quy_doi, 0) - COALESCE(s.std_time_quy_doi, 0)) * l.actual_qty
        END AS bag_pass_std_time,
        CASE
            WHEN l.is_wc_out = 1 THEN 0  -- đã out công đoạn hiện tại thì wc_std_time = 0
            ELSE 
                COALESCE(s.std_time_quy_doi, 0) * l.actual_qty
        END AS wc_std_time
    FROM add_total_std_time l
    LEFT JOIN {{ ref("khsx_dim_bag_std_time_quy_doi") }} s
    ON l.bag_number = s.bag_number
    AND l.item_no = s.item_no
    AND l.bom_wc_name = s.wc_name  -- Chỉ lấy wc hiện tại, giữ số dòng không đổi
),

add_production_line_hieu_dung AS (
    SELECT
        l.*,
        coalesce(r.total_gio_lam_hieu_dung_cua_line, 0) as total_gio_lam_hieu_dung_cua_line
    FROM add_std_time_with_multiplier l
    LEFT JOIN {{ ref("khsx_wc_group_gio_lam_hieu_dung")  }} r
    ON l.wc_name_group_adj = r.wc_group
    AND l.department_name = r.department_name
)
,
add_missing_times AS (
    SELECT 
        l. *,
        coalesce(r.count_findings_missing, 0) as count_findings_missing,
        coalesce(r.count_findings_return, 0) as count_findings_return,
        coalesce(r.count_stones_missing, 0) as count_stones_missing
    FROM add_production_line_hieu_dung l 
    LEFT JOIN {{ ref("khsx_stg_tblBagMissingComp") }} r
    ON l.bag_number = r.bag_number

),

add_missing_qty AS (
    SELECT 
        *,
        case when count_findings_missing > 0 then actual_qty_adj * count_findings_missing else 0 end as qty_findings_missing,
        case when count_findings_return > 0 then actual_qty_adj * count_findings_return else 0 end as qty_findings_return,

        case when count_stones_missing > 0 then actual_qty_adj * count_stones_missing else 0 end as qty_stones_missing,
                
        case when count_information > 0 then actual_qty_adj * count_information else 0 end as qty_information,
        case when count_adjust_mould > 0 then actual_qty_adj * count_adjust_mould else 0 end as qty_adjust_mould,
        case when count_recasting > 0 then actual_qty_adj * count_recasting else 0 end as qty_recasting
    FROM add_missing_times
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
        CAST(TO_CHAR(casting_date_target, 'YYYYMMDD') AS INT) AS casting_date_target_key,

        CAST(TO_CHAR(finding_in_actual, 'YYYYMMDD') AS INT) AS finding_in_date_key,
        CAST(TO_CHAR(finding_out_actual, 'YYYYMMDD') AS INT) AS finding_out_date_key,
        CAST(TO_CHAR(casting_date_actual, 'YYYYMMDD') AS INT) AS casting_date_key,
        -- Chênh lệch tháng giữa planned_date và packing_date (Plan - Packing)
        -- Tái sử dụng chênh lệch tháng Plan - Packing đã tính từ src_order_detail
        plan_to_packing_month_diff AS diff_month_planning_packing,
        -- Chênh lệch tháng giữa planned_date và invoice_date (Plan - Invoice)
        -- Tái sử dụng chênh lệch tháng Plan - Invoice đã tính từ src_order_detail
        plan_to_invoice_month_diff AS diff_month_planning_invoice,
        -- Chênh lệch tháng giữa customer_date và packing_date (SO - Packing)
        CASE
            WHEN packing_date IS NULL OR customer_date IS NULL THEN NULL
            ELSE
                (DATE_PART('year', packing_date) - DATE_PART('year', customer_date)) * 12
                + (DATE_PART('month', packing_date) - DATE_PART('month', customer_date))
        END AS diff_month_so_packing,
        -- Chênh lệch tháng giữa customer_date và invoice_date (SO - Invoice)
        CASE
            WHEN invoice_date IS NULL OR customer_date IS NULL THEN NULL
            ELSE
                (DATE_PART('year', invoice_date) - DATE_PART('year', customer_date)) * 12
                + (DATE_PART('month', invoice_date) - DATE_PART('month', customer_date))
        END AS diff_month_so_invoice,
        --
        CASE 
            WHEN packing_date IS NULL AND current_date > finish_date + interval '2 days' THEN 'Chưa Packing - Trễ nghiêm trọng' --1
            WHEN packing_date IS NULL AND current_date > finish_date THEN 'Chưa Packing - Trễ' --1
            WHEN packing_date IS NULL AND current_date <= finish_date THEN 'Chưa Packing - Chưa tới hạn' --4
            WHEN packing_date <= finish_date THEN 'Packing - Đúng hạn' --3
            WHEN packing_date > finish_date + interval '2 days' THEN 'Packing - Trễ nghiêm trọng' --2
            WHEN packing_date > finish_date THEN 'Packing - Trễ' --2
            ELSE 'NAN'  -- finish_date is null
        END AS packing_status,
        -- tạo thêm cột packing_status_2 giành cho anh Đồng: 
        CASE 
            WHEN packing_date IS NULL AND current_date > finish_date THEN 'Packing - Trễ'
            WHEN packing_date IS NULL AND current_date <= finish_date THEN 'Chưa Packing'
            WHEN packing_date <= finish_date THEN 'Packing - Đúng hạn'
            WHEN packing_date > finish_date THEN 'Packing - Trễ'
            ELSE 'NAN'  -- finish_date is null
        END AS packing_status_2,


        *
    FROM add_missing_qty
),
date_in_wip AS (
    SELECT 
        bh.bag_number,
        MIN(
            CASE
                WHEN bh.wc_name_adj IN ('Waiting Order MF', 'Wax', 'Order MF', 'Wax injection', 'Wax setting')  -- đổi fp sang bh
                THEN bh.date_in 
            END
        ) AS waiting_order_mf_date,
        MIN(
            CASE 
                WHEN bh.wc_name_adj LIKE 'Planning%' 
                THEN bh.date_out
            END
        ) AS after_planout_date


    FROM {{ ref('khsx_stg_baghistory') }} bh
    GROUP BY 
        bh.bag_number
),

final_prepared_with_plan_buckets AS (
    SELECT
        fp.*,
        CASE
            WHEN diff_month_so_packing IS NULL THEN NULL
            WHEN diff_month_so_packing = 0 THEN 'a. M'
            WHEN diff_month_so_packing = 1 THEN 'b. M+1'
            WHEN diff_month_so_packing = 2 THEN 'c. M+2'
            WHEN diff_month_so_packing = 3 THEN 'd. M+3'
            ELSE 'e. >= M+4'
        END AS packing_vs_so_month_range,

        CASE
            WHEN diff_month_so_invoice IS NULL THEN NULL
            WHEN diff_month_so_invoice = 0 THEN 'a. M'
            WHEN diff_month_so_invoice = 1 THEN 'b. M+1'
            WHEN diff_month_so_invoice = 2 THEN 'c. M+2'
            WHEN diff_month_so_invoice = 3 THEN 'd. M+3'
            ELSE 'e. >= M+4'
        END AS invoice_vs_so_month_range,
        -- Bucket so sánh tháng Packing so với Plan (Packing vs plan month range)
        CASE
            WHEN diff_month_planning_packing IS NULL THEN NULL
            WHEN diff_month_planning_packing <= -4 THEN 'e. Trước M-3'
            WHEN diff_month_planning_packing <= -3 THEN 'd. M-3'
            WHEN diff_month_planning_packing <= -2 THEN 'c. M-2'
            WHEN diff_month_planning_packing <= -1 THEN 'b. M-1'
            ELSE 'a. M'
        END AS packing_vs_plan_month_range,
        -- Nhãn mô tả bucket so sánh tháng Packing vs Plan (Packing vs plan month range label)
        CASE
            WHEN diff_month_planning_packing IS NULL THEN NULL
            WHEN diff_month_planning_packing <= -4 THEN 'Trước Packing hơn 3 tháng'
            WHEN diff_month_planning_packing = -3 THEN 'Trước Packing 3 tháng'
            WHEN diff_month_planning_packing = -2 THEN 'Trước Packing 2 tháng'
            WHEN diff_month_planning_packing = -1 THEN 'Trước Packing 1 tháng'
            ELSE 'Cùng tháng với Packing'
        END AS packing_vs_plan_month_range_label,
        -- Bucket so sánh tháng Invoice so với Plan (Invoice vs plan month range)
        CASE
            WHEN diff_month_planning_invoice IS NULL THEN NULL
            WHEN diff_month_planning_invoice <= -4 THEN 'e. Trước M-3'
            WHEN diff_month_planning_invoice <= -3 THEN 'd. M-3'
            WHEN diff_month_planning_invoice <= -2 THEN 'c. M-2'
            WHEN diff_month_planning_invoice <= -1 THEN 'b. M-1'
            ELSE 'a. M'
        END AS invoice_vs_plan_month_range,
        -- Nhãn mô tả bucket so sánh tháng Invoice vs Plan (Invoice vs plan month range label)
        CASE
            WHEN diff_month_planning_invoice IS NULL THEN NULL
            WHEN diff_month_planning_invoice <= -4 THEN 'Trước Invoice hơn 3 tháng'
            WHEN diff_month_planning_invoice = -3 THEN 'Trước Invoice 3 tháng'
            WHEN diff_month_planning_invoice = -2 THEN 'Trước Invoice 2 tháng'
            WHEN diff_month_planning_invoice = -1 THEN 'Trước Invoice 1 tháng'
            ELSE 'Cùng tháng với Invoice'
        END AS invoice_vs_plan_month_range_label
    FROM final_prepared fp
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


    FROM final_prepared_with_plan_buckets fp
    LEFT JOIN date_in_wip dw 
        ON fp.bag_number = dw.bag_number
)



SELECT * FROM final_bag_with_prodtime
-- joined_finish_gap_date