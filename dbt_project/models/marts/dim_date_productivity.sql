with spine as (
    {{ dbt_utils.date_spine(
        datepart='day',
        start_date="cast('2023-01-01' as date)",
        end_date="cast('2030-01-01' as date)"
    ) }}
)

select
    date_day,

    -- Ngày
    extract(day from date_day) as day_of_month,

    -- Tuần trong năm (ISO week)
    extract(week from date_day) as week_of_year,

    -- Tuần trong tháng
    (extract(week from date_day) - extract(week from date_trunc('month', date_day)) + 1) as week_of_month,

    -- Tháng (dạng số và tên)
    extract(month from date_day) as month_number,
    to_char(date_day, 'Month') as month_name_en,
    concat('Tháng ', extract(month from date_day)) as month_name_vi,   

    -- Quý
    extract(quarter from date_day) as quarter_number,

    -- Năm
    extract(year from date_day) as year_number,

    -- Khoảng thời gian tuần (Thứ 2 – Chủ nhật, chỉ ngày/tháng)
    concat(
        to_char(date_trunc('week', date_day), 'DD/MM'),
        ' - ',
        to_char(date_trunc('week', date_day) + interval '6 day', 'DD/MM')
    ) as week_range,

    -- Tháng năng suất (từ 25 tháng trước đến 24 tháng này)
    case
        when extract(day from date_day) >= 25
            then to_char(date_day + interval '1 month', 'YYYY-MM')
        else
            to_char(date_day, 'YYYY-MM')
    end as productivity_month_year,
    case
        when extract(day from date_day) >= 25
            then to_char(date_day + interval '1 month', 'MM')
        else
            to_char(date_day, 'MM')
    end as productivity_month,
    -- Năm năng suất (từ 25 tháng trước đến 24 tháng này)
    case
        when extract(day from date_day) >= 25
            then extract(year from date_day + interval '1 month')
        else
            extract(year from date_day)
    end as productivity_year,

    -- Tên tháng năng suất tiếng Việt
    concat(
        'Tháng ',
        extract(
            month from
            (case
                when extract(day from date_day) >= 25
                    then date_day + interval '1 month'
                else date_day
            end)
        )
    ) as productivity_month_name_vi

from spine
