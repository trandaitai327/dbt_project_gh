with base as (
    select distinct shift_id
    from {{ ref('stg_checkinout') }}
    where shift_id is not null
)
select
    row_number() over (order by shift_id) as shift_key,
    shift_id
from base
