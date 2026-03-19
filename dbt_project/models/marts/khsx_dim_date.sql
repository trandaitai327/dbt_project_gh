{{ config(
    materialized = 'table'
) }}

with base as (
    select 
        generate_series(
            '2017-01-01'::date,
            '2030-12-31'::date,
            interval '1 day'
        ) as date_value
),

calculated as (
    select
        to_char(date_value, 'YYYYMMDD')::int                     as date_key,
        date_value                                               as date,
        extract(day from date_value)                             as day,
        extract(dow from date_value) + 1                         as day_of_week,
        to_char(date_value, 'FMDay')                             as day_name,
        left(to_char(date_value, 'Dy'), 3)                       as day_name_short,
        extract(week from date_value)                            as week_of_year,
        ceil(extract(day from date_value) / 7.0)                 as week_of_month,
        extract(month from date_value)                           as month,
        to_char(date_value, 'FMMonth')                           as month_name,
        left(to_char(date_value, 'Mon'), 3)                      as month_name_short,
        concat('Tháng ', extract(month from date_value)) as month_name_vi,   
        date_trunc('month', date_value)::date                    as first_day_of_month,
        (date_trunc('month', date_value) + interval '1 month - 1 day')::date as last_day_of_month,
        extract(quarter from date_value)                         as quarter,
        concat('Q', extract(quarter from date_value)::text)      as quarter_name,
        extract(year from date_value)                            as year,
        extract(year from date_value)                            as fiscal_year,
        extract(quarter from date_value)                         as fiscal_quarter,
        extract(month from date_value)                           as fiscal_month,
        extract(dow from date_value) as dow,
        case when extract(dow from date_value) in (0,6) then 1 else 0 end as is_weekend,
        0 as is_holiday,
        case when extract(dow from date_value) not in (0,6) then 1 else 0 end as is_working_day,
        case when date_trunc('month', date_value) = date_trunc('month', current_date) then 1 else 0 end as is_current_month,
        case when extract(year from date_value) = extract(year from current_date) then 1 else 0 end as is_current_year,
        case when date_trunc('month', date_value) = date_trunc('month', (current_date - interval '1 month')) then 1 else 0 end as is_previous_month,
        case when extract(year from date_value) = extract(year from (current_date - interval '1 year')) then 1 else 0 end as is_previous_year,
        concat(
            to_char(date_trunc('week', date_value), 'DD/MM'),
            ' - ',
            to_char(date_trunc('week', date_value) + interval '6 day', 'DD/MM')
        ) as week_range
    from base
),
post_calculated as (
    select
        *,
        CASE
            WHEN date_key - TO_CHAR(NOW(), 'YYYYMMDD')::int <= 0 THEN 'True' 
            ELSE 'False'
        END AS is_until_today
    from calculated
)

select *
from post_calculated
