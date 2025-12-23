with dates as (

    -- tạo dải ngày, ví dụ từ 2015-01-01 đến 2030-12-31
    select 
        cast(d as date) as full_date
    from generate_series(
        date '2015-01-01',
        date '2030-12-31',
        interval '1 day'
    ) as t(d)

),

dates_with_week as (
    select
        full_date,
        extract(year from full_date) as year,
        extract(month from full_date) as month,
        extract(week from full_date) as iso_week,
        -- Tính ngày bắt đầu (thứ 2) của tuần ISO
        -- isodow: 1=Monday, 7=Sunday
        full_date - (extract(isodow from full_date)::int - 1) as week_start_date,
        full_date - (extract(isodow from full_date)::int - 1) + 6 as week_end_date
    from dates
),

dates_with_week_number as (
    select
        full_date,
        year,
        month,
        iso_week,
        week_start_date,
        week_end_date,
        -- Đánh số thứ tự tuần ISO trong mỗi tháng, bắt đầu từ 1
        -- Sử dụng week_start_date để đảm bảo tuần được đánh số đúng, kể cả khi tuần trải qua năm
        dense_rank() over (
            partition by year, month 
            order by week_start_date
        ) as week_of_month
    from dates_with_week
)

select
    cast(to_char(d.full_date, 'YYYYMMDD') as int) as date_key,
    d.full_date as date,
    extract(year from d.full_date) as year,
    extract(quarter from d.full_date) as quarter,
    extract(month from d.full_date) as month,
    extract(day from d.full_date) as day,
    extract(dow from d.full_date) as day_of_week,  -- 0=Sunday, 1=Monday...
    extract(doy from d.full_date) as day_of_year,
    to_char(d.full_date, 'Dy') as day_name,
    -- Tuần trong năm (ISO week)
    extract(week from d.full_date) as week_of_year,
    -- Tuần trong tháng (ISO week, đánh số từ 1 trong mỗi tháng)
    w.week_of_month,
    -- Khoảng ngày của tuần ISO (thứ 2 đến Chủ nhật)
    concat(
        
        to_char(w.week_start_date, 'dd/mm'),
        ' - ',
        to_char(w.week_end_date, 'dd/mm')
        
    ) as range_of_week,

    -- Tháng (dạng số và tên)
    --extract(month from d.full_date) as month_number,
    to_char(d.full_date, 'Month') as month_name_en,
    concat('Tháng ', extract(month from d.full_date)) as month_name_vi,  
    case 
        when extract(dow from d.full_date) in (0,6) then true
        else false
    end as is_weekend
from dates d
join dates_with_week_number w on d.full_date = w.full_date
