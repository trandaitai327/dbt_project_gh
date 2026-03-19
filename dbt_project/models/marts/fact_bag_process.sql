{{ config(
    materialized='table',
    indexes=[
        { 'columns': ['bag_number'] }
    ]
) }}

select {{ dbt_utils.generate_surrogate_key(['bag_number','wc_code','date_in']) }} as baghistory_key,
{{ dbt_utils.generate_surrogate_key(['bh.bag_number']) }} as bag_key,*
    -- bh.bag_number,
    -- bh.wc_code,
    -- bh.date_in,
    -- bh.date_out,
    -- bh.input_qty,
    -- bh.reject_qty,
    -- bh.repair_qty,
    -- case when bh.input_qty > 0 then (bh.input_qty - coalesce(bh.reject_qty,0)) / bh.input_qty else null end as yield_rate,
    -- case when bh.input_qty > 0 then coalesce(bh.reject_qty,0) / bh.input_qty else null end as reject_rate
from {{ ref('stg_baghistory') }} bh
