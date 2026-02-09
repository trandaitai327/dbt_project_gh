{{ config(materialized='table') }}

-- Theo dõi tồn đầu kỳ – nhập – xuất – tồn cuối kỳ theo khoảng thời gian
-- Có thể filter theo ngày, tuần, tháng, quý, năm

with fact_stock as (
    select
        trans_date,
        warehouse_code,
        location_code,
        item_no,
        begin_qty,
        begin_weight,
        begin_24k_weight,
        stock_in_qty,
        stock_in_weight,
        stock_in_24k_weight,
        stock_out_qty,
        stock_out_weight,
        stock_out_24k_weight,
        ending_qty,
        ending_weight,
        ending_24k_weight
    from {{ ref('fact_daily_stock') }}
),

date_dim as (
    select
        date,
        year as year_number,
        quarter as quarter_number,
        month as month_number,
        month_name_vi,
        week_of_year,
        range_of_week as week_range
    from {{ ref('dim_date') }}
),

daily_with_date_dim as (
    select
        f.*,
        d.year_number,
        d.quarter_number,
        d.month_number,
        d.month_name_vi,
        d.week_of_year,
        d.week_range
    from fact_stock f
    left join date_dim d on f.trans_date = d.date
),

-- Tính tồn đầu kỳ (ngày đầu tiên trong kỳ)
beginning_period as (
    select
        year_number,
        quarter_number,
        month_number,
        month_name_vi,
        week_of_year,
        week_range,
        warehouse_code,
        location_code,
        item_no,
        trans_date,
        begin_qty as period_begin_qty,
        begin_weight as period_begin_weight,
        begin_24k_weight as period_begin_24k_weight,
        row_number() over (
            partition by 
                year_number,
                quarter_number,
                month_number,
                week_of_year,
                warehouse_code,
                location_code,
                item_no
            order by trans_date
        ) as rn
    from daily_with_date_dim
),

-- Tính tổng nhập - xuất trong kỳ
period_movements as (
    select
        year_number,
        quarter_number,
        month_number,
        month_name_vi,
        week_of_year,
        week_range,
        warehouse_code,
        location_code,
        item_no,
        sum(stock_in_qty) as period_stock_in_qty,
        sum(stock_in_weight) as period_stock_in_weight,
        sum(stock_in_24k_weight) as period_stock_in_24k_weight,
        sum(stock_out_qty) as period_stock_out_qty,
        sum(stock_out_weight) as period_stock_out_weight,
        sum(stock_out_24k_weight) as period_stock_out_24k_weight
    from daily_with_date_dim
    group by
        year_number,
        quarter_number,
        month_number,
        month_name_vi,
        week_of_year,
        week_range,
        warehouse_code,
        location_code,
        item_no
),

-- Tính tồn cuối kỳ (ngày cuối cùng trong kỳ)
ending_period_raw as (
    select
        year_number,
        quarter_number,
        month_number,
        month_name_vi,
        week_of_year,
        week_range,
        warehouse_code,
        location_code,
        item_no,
        trans_date,
        ending_qty as period_ending_qty,
        ending_weight as period_ending_weight,
        ending_24k_weight as period_ending_24k_weight,
        row_number() over (
            partition by 
                year_number,
                quarter_number,
                month_number,
                week_of_year,
                warehouse_code,
                location_code,
                item_no
            order by trans_date desc
        ) as rn
    from daily_with_date_dim
),

-- Filter chỉ lấy rn = 1 để tránh duplicate
beginning_period_filtered as (
    select
        year_number,
        quarter_number,
        month_number,
        month_name_vi,
        week_of_year,
        week_range,
        warehouse_code,
        location_code,
        item_no,
        period_begin_qty,
        period_begin_weight,
        period_begin_24k_weight
    from beginning_period
    where rn = 1
),

ending_period_filtered as (
    select
        year_number,
        quarter_number,
        month_number,
        month_name_vi,
        week_of_year,
        week_range,
        warehouse_code,
        location_code,
        item_no,
        period_ending_qty,
        period_ending_weight,
        period_ending_24k_weight
    from ending_period_raw
    where rn = 1
)

select
    coalesce(b.year_number, p.year_number, e.year_number) as year_number,
    coalesce(b.quarter_number, p.quarter_number, e.quarter_number) as quarter_number,
    coalesce(b.month_number, p.month_number, e.month_number) as month_number,
    coalesce(b.month_name_vi, p.month_name_vi, e.month_name_vi) as month_name_vi,
    coalesce(b.week_of_year, p.week_of_year, e.week_of_year) as week_of_year,
    coalesce(b.week_range, p.week_range, e.week_range) as week_range,
    coalesce(b.warehouse_code, p.warehouse_code, e.warehouse_code) as warehouse_code,
    coalesce(b.location_code, p.location_code, e.location_code) as location_code,
    coalesce(b.item_no, p.item_no, e.item_no) as item_no,
    
    -- Tồn đầu kỳ
    coalesce(b.period_begin_qty, 0) as period_begin_qty,
    coalesce(b.period_begin_weight, 0) as period_begin_weight,
    coalesce(b.period_begin_24k_weight, 0) as period_begin_24k_weight,
    
    -- Nhập trong kỳ
    coalesce(p.period_stock_in_qty, 0) as period_stock_in_qty,
    coalesce(p.period_stock_in_weight, 0) as period_stock_in_weight,
    coalesce(p.period_stock_in_24k_weight, 0) as period_stock_in_24k_weight,
    
    -- Xuất trong kỳ
    coalesce(p.period_stock_out_qty, 0) as period_stock_out_qty,
    coalesce(p.period_stock_out_weight, 0) as period_stock_out_weight,
    coalesce(p.period_stock_out_24k_weight, 0) as period_stock_out_24k_weight,
    
    -- Tồn cuối kỳ (tính từ công thức để đảm bảo đúng)
    -- Lưu ý: StockOUT đã là số âm trong dữ liệu nguồn, nên dùng công thức cộng
    coalesce(b.period_begin_qty, 0) + coalesce(p.period_stock_in_qty, 0) + coalesce(p.period_stock_out_qty, 0) as period_ending_qty,
    coalesce(b.period_begin_weight, 0) + coalesce(p.period_stock_in_weight, 0) + coalesce(p.period_stock_out_weight, 0) as period_ending_weight,
    coalesce(b.period_begin_24k_weight, 0) + coalesce(p.period_stock_in_24k_weight, 0) + coalesce(p.period_stock_out_24k_weight, 0) as period_ending_24k_weight,
    
    -- Tồn cuối kỳ từ dữ liệu thực tế (để so sánh/validation)
    coalesce(e.period_ending_qty, 0) as actual_ending_qty,
    coalesce(e.period_ending_weight, 0) as actual_ending_weight,
    coalesce(e.period_ending_24k_weight, 0) as actual_ending_24k_weight,
    
    -- Validation: Kiểm tra sự khác biệt giữa calculated và actual
    -- Lưu ý: StockOUT đã là số âm, nên dùng công thức cộng
    abs(
        (coalesce(b.period_begin_qty, 0) + coalesce(p.period_stock_in_qty, 0) + coalesce(p.period_stock_out_qty, 0)) - 
        coalesce(e.period_ending_qty, 0)
    ) as ending_qty_difference,
    abs(
        (coalesce(b.period_begin_weight, 0) + coalesce(p.period_stock_in_weight, 0) + coalesce(p.period_stock_out_weight, 0)) - 
        coalesce(e.period_ending_weight, 0)
    ) as ending_weight_difference,
    abs(
        (coalesce(b.period_begin_24k_weight, 0) + coalesce(p.period_stock_in_24k_weight, 0) + coalesce(p.period_stock_out_24k_weight, 0)) - 
        coalesce(e.period_ending_24k_weight, 0)
    ) as ending_24k_weight_difference

from beginning_period_filtered b
full outer join period_movements p
    on b.year_number = p.year_number
    and b.quarter_number = p.quarter_number
    and b.month_number = p.month_number
    and b.week_of_year = p.week_of_year
    and b.warehouse_code = p.warehouse_code
    and b.location_code = p.location_code
    and b.item_no = p.item_no
full outer join ending_period_filtered e
    on coalesce(b.year_number, p.year_number) = e.year_number
    and coalesce(b.quarter_number, p.quarter_number) = e.quarter_number
    and coalesce(b.month_number, p.month_number) = e.month_number
    and coalesce(b.week_of_year, p.week_of_year) = e.week_of_year
    and coalesce(b.warehouse_code, p.warehouse_code) = e.warehouse_code
    and coalesce(b.location_code, p.location_code) = e.location_code
    and coalesce(b.item_no, p.item_no) = e.item_no

order by 
    year_number desc,
    quarter_number desc,
    month_number desc,
    week_of_year desc,
    warehouse_code,
    location_code,
    item_no

