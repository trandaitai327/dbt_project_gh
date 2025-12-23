

with mh as (
    select * from {{ ref('stg_mistakehistory') }}
)

select
    {{ dbt_utils.generate_surrogate_key(['code','bag_number','mistake_code']) }} as mistakehistory_key,
    mh.worker_id,
     
     mh.worker_id_subj,
     
    --{{ dbt_utils.generate_surrogate_key(['mh.bag_number']) }} as bag_key,
    mh.wc_code,
    cast(to_char(mh.mistake_date, 'YYYYMMDD') as int) as date_key,
    mh.bag_number,
    mh.mistake_qty,
    mh.mistake_code,
    mh.broken_stone_qty,
    mh.bag_qty,
    mh.repair,
    mh.recast,
    mh.easy,
    mh.hard,
    mh.subjective,
    mh.objective,
    mh.department,
    mh.input_user
from mh

