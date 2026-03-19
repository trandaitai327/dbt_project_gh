{{ config(
    materialized='table',
    indexes=[
        { 'columns': ['bag_number'] }
    ]
) }}




with base as (
    select
        bag_number,
        order_number,
        item_no,
        drawing_no,
        qty,
        lop,
        weight,
        customer_code,
        order_type,
        origin,
        sites,
        production_process,
        start_date,
        finish_date,
        line,
        source,
        case
            when left(drawing_no,3) = 'NCB' then 'Dây máy'

            when left(drawing_no,2) in ('SC','JS','SK') then 'Bộ'
            when left(drawing_no,2) in ('EA','EH','JE','EC') then 'Bông tai'
            when left(drawing_no,2) = 'EK' then 'Bông tai trẻ em'
            when left(drawing_no,2) = 'BR' then 'Cài áo'
            when left(drawing_no,2) in ('JN','NA','NH') then 'Dây chuyền'
            when left(drawing_no,2) = 'NK' then 'Dây chuyền trẻ em'
            when left(drawing_no,2) = 'NF' then 'Dây máy'
            when left(drawing_no,2) = 'WR' then 'Đồng hồ dạng nhẫn'
            when left(drawing_no,2) = 'WB' then 'Đồng hồ dạng vòng'
            when left(drawing_no,2) = 'WM' then 'Đồng hồ Nam'
            when left(drawing_no,2) = 'KC' then 'Kiềng cổ'
            when left(drawing_no,2) = 'LC' then 'Lắc chân'
            when left(drawing_no,2) in ('JL','LA','LH') then 'Lắc tay'
            when left(drawing_no,2) = 'LF' then 'Lắc tay máy'
            when left(drawing_no,2) = 'LM' then 'Lắc tay Nam'
            when left(drawing_no,2) = 'LK' then 'Lắc tay trẻ em'
            when left(drawing_no,2) in ('JP','PA','PH','PC') then 'Mặt dây'
            when left(drawing_no,2) = 'PM' then 'Mặt dây Nam'
            when left(drawing_no,2) = 'PK' then 'Mặt dây trẻ em'
            when left(drawing_no,2) in ('JR','RA','RC','RH') then 'Nhẫn'
            when left(drawing_no,2) = 'RW' then 'Nhẫn cưới'
            when left(drawing_no,2) = 'RM' then 'Nhẫn Nam'
            when left(drawing_no,2) = 'RK' then 'Nhẫn trẻ em'
            when left(drawing_no,2) in ('BC','BA','BH','JB') then 'Vòng tay'
            when left(drawing_no,2) = 'BK' then 'Vòng tay trẻ em'

            when left(drawing_no,1) = 'E' then 'Bông tai'
            when left(drawing_no,1) = 'N' then 'Dây chuyền'
            when left(drawing_no,1) = 'W' then 'Đồng hồ nữ'
            when left(drawing_no,1) = 'L' then 'Lắc tay'
            when left(drawing_no,1) = 'P' then 'Mặt dây'
            when left(drawing_no,1) = 'R' then 'Nhẫn'
            when left(drawing_no,1) = 'G' then 'Quà tặng'
            when left(drawing_no,1) = 'B' then 'Vòng tay'
            when left(drawing_no,1) = 'S' then 'Bộ'
            else 'Other'
        end as loai_hang
    from {{ ref('stg_bagheader') }}
),



 chung AS (
    SELECT 
        a.*,
        b.min_date,
        b.max_date
    FROM base a
    LEFT JOIN (
        SELECT 
            bag_number,
            MIN(date_in) AS min_date,
            MAX(date_in) AS max_date
        FROM {{ ref('fact_baghistory') }}  
        GROUP BY bag_number
    ) b ON a.bag_number = b.bag_number
),

-- Tính theo tháng
expanded_month AS (
    SELECT
        bag_number,
        min_date,
        max_date,
        generate_series(
            date_trunc('month', min_date),
            date_trunc('month', max_date),
            interval '1 month'
        ) AS period_start
    FROM chung
),
month_duration AS (
    SELECT
        bag_number,
        period_start AS month_start,
        LEAST(max_date, (period_start + interval '1 month')) 
          - GREATEST(min_date, period_start) AS duration
    FROM expanded_month
),

-- Tính theo tuần
expanded_week AS (
    SELECT
        bag_number,
        min_date,
        max_date,
        generate_series(
            date_trunc('week', min_date),
            date_trunc('week', max_date),
            interval '1 week'
        ) AS period_start
    FROM chung
),
week_duration AS (
    SELECT
        bag_number,
        period_start AS week_start,
        LEAST(max_date, (period_start + interval '1 week')) 
          - GREATEST(min_date, period_start) AS duration
    FROM expanded_week
),

-- Chọn tháng và tuần chiếm nhiều thời gian nhất
main_month AS (
    SELECT DISTINCT ON (bag_number)
        bag_number,
        TO_CHAR(month_start, 'YYYY-MM') AS main_month
    FROM month_duration
    ORDER BY bag_number, duration DESC
),
main_week AS (
    SELECT DISTINCT ON (bag_number)
        bag_number,
        TO_CHAR(week_start, 'IYYY-IW') AS main_week
    FROM week_duration
    ORDER BY bag_number, duration DESC
)

-- Kết quả cuối cùng
SELECT 
    c.*,
    case 
        when c.loai_hang = 'Bộ' then qty * 4 
        else qty 
    end as qty_adj,
    m.main_month,
    w.main_week
FROM chung c
LEFT JOIN main_month m ON c.bag_number = m.bag_number
LEFT JOIN main_week w ON c.bag_number = w.bag_number
