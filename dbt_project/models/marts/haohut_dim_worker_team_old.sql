with src as (
    select 
        worker_team, 
        sites, 
        worker_department,
        worker_id
    from {{ ref('haohut_stg_journal_header') }}
    where worker_team is not null and worker_id in (
        select worker_id from {{ ref('worker_team') }}
    )
    group by 1, 2, 3, 4
),
add_key as (
    select 
        *,
        {{ dbt_utils.generate_surrogate_key(['worker_team', 'sites', 'worker_department', 'worker_id']) }} as worker_team_key
    from src
)

select *
from add_key
