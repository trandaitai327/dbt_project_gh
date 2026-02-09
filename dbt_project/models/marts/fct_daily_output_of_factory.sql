{{ config(materialized='table')}}

select
    to_date(date_out, 'DD/MM/YYYY') as date_out,
    sites,
    production_process,
    wc_name,
    std_process,
    type_name,
    department,
    production_line,
    upper(bag_number) as bag_number,
    total_qty,
    total_weight,
    total_weight_24k,
    std_time,
    stone_weight,
    metal_weight
from {{ ref('stg_daily_output_of_factory') }}