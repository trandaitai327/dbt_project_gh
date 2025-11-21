with base as (
    select distinct
        production_process_id as process_id
        --link_department      as link_department
    from {{ ref('stg_department') }}
)
select
    row_number() over (order by process_id) as process_key,
    process_id
    --link_department
from base
