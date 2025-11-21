{{ config(materialized='table') }}

select *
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
