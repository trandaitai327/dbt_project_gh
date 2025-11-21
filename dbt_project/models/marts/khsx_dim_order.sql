{{ 
    config(materialized = 'table')
}}

WITH
--  Lấy dữ liệu gốc từ staging
src_order_header AS (
    SELECT
        *
    FROM {{ ref('khsx_stg_orderheader') }}
),

joined_is_in_wip AS (
    SELECT
        l.*,
        r.is_order_in_bagheader
    FROM src_order_header l
    LEFT JOIN {{ ref('khsx_fct_bag_summary') }} r
        ON l.order_id = r.order_id
),
--  Join vào fact để lấy thông tin sản xuất
joined AS (
    SELECT
        l.*,
        r.max_production_duration_days,
        r.po_qty_adj,
        r.min_finish_date, 
        r.max_plan_to_invoice_day_diff AS diff_day_po
    FROM joined_is_in_wip l
    LEFT JOIN {{ ref('khsx_fct_bag_summary') }} r
        ON l.order_id = r.order_id
),

--  Tính toán thêm cột ngày còn lại và phân loại range
final AS (
    SELECT
        *,
        -- Số ngày còn lại (dương nếu chưa đến hạn, âm nếu trễ)
        (min_finish_date::date - CURRENT_DATE) AS remaining_days,

        -- Phân loại theo range
        CASE
            WHEN (min_finish_date::date - CURRENT_DATE) <= 0 THEN 'e. Trễ'
            WHEN (min_finish_date::date - CURRENT_DATE) <= 5 THEN 'd. 0 - 5'
            WHEN (min_finish_date::date - CURRENT_DATE) <= 10 THEN 'c. 6 - 10'
            WHEN (min_finish_date::date - CURRENT_DATE) < 20 THEN 'b. 11 - 20'
            ELSE 'a. >20 ngày'
        END AS remaining_days_range,
        -- Phân loại range số lượng trong PO
        CASE
            WHEN po_qty_adj <= 100 THEN '0-100'
            WHEN po_qty_adj <= 200 THEN '100-200'
            WHEN po_qty_adj <= 300 THEN '200-300'
            WHEN po_qty_adj <= 400 THEN '300-400'
            WHEN po_qty_adj <= 500 THEN '400-500'
            WHEN po_qty_adj <= 600 THEN '500-600'
            WHEN po_qty_adj <= 900 THEN '700-900'
            WHEN po_qty_adj <= 1200 THEN '900-1200'
            ELSE 'Lớn hơn 1200'
        END AS qty_po_range,
    CASE
        WHEN diff_day_po < 7  THEN '1. Dưới 7 ngày'
        WHEN diff_day_po < 11 THEN '2. 7–10 ngày'
        WHEN diff_day_po < 16 THEN '3. 11–15 ngày'
        WHEN diff_day_po < 21 THEN '4. 16–20 ngày'
        ELSE '5. Trên 20 ngày'
    END AS diff_day_po_range
    FROM joined
   
)


SELECT * FROM final
