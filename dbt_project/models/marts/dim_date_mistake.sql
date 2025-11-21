with dates as (

    -- tạo dải ngày, ví dụ từ 2015-01-01 đến 2030-12-31
    select 
        cast(d as date) as full_date
    from generate_series(
        date '2015-01-01',
        date '2030-12-31',
        interval '1 day'
    ) as t(d)

)

select
    cast(to_char(full_date, 'YYYYMMDD') as int) as date_key,
    full_date as date,
    extract(year from full_date) as year,
    extract(quarter from full_date) as quarter,
    extract(month from full_date) as month,
    extract(day from full_date) as day,
    extract(dow from full_date) as day_of_week,  -- 0=Sunday, 1=Monday...
    extract(doy from full_date) as day_of_year,
    to_char(full_date, 'Dy') as day_name,
    -- Tuần trong năm (ISO week)
    extract(week from full_date) as week_of_year,

    -- Tuần trong tháng
    (extract(week from full_date) - extract(week from date_trunc('month', full_date)) + 1) as week_of_month,

    -- Tháng (dạng số và tên)
    extract(month from full_date) as month_number,
    to_char(full_date, 'Month') as month_name_en,
    concat('Tháng ', extract(month from full_date)) as month_name_vi,  
    case 
        when extract(dow from full_date) in (0,6) then true
        else false
    end as is_weekend
from dates
