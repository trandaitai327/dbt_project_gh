with bh as (
    select * from {{ ref('stg_baghistory') }}
)

select
    {{ dbt_utils.generate_surrogate_key(['bag_number','wc_code','date_in']) }} as baghistory_key,
    --{{ dbt_utils.generate_surrogate_key(['bh.bag_number']) }} as bag_key,
    bh.wc_code,
    cast(to_char(bh.date_in, 'YYYYMMDD') as int) as date_in_key,
    cast(to_char(bh.date_out, 'YYYYMMDD') as int) as date_out_key,
    bh.bag_number,
    bh.qty,
    bh.weight_in,
    bh.weight_out,
    bh.stone_qty,
    bh.stone_weight,
    bh.reject_qty,
    bh.reject_weight,
    bh.dust_weight,
    bh.repair_qty,
    bh.for_worker,
    bh.date_in,
    bh.date_out,
    bh.type
from bh
