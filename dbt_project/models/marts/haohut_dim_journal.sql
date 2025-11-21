with src as (
    select distinct journal_id, facility, worker_id, worker_team, from_date, to_date, status, sites, production_process, worker_department
    from {{ ref('haohut_stg_journal_header') }}
    where worker_id in (
        select worker_id from {{ ref('haohut_dim_worker_team') }}
    )
)

select 
    *,
    {{ dbt_utils.generate_surrogate_key(['journal_id'])}} as journal_key
from src

