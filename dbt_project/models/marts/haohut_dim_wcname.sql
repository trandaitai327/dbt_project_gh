with src as (
    select 
        wc_name, 
        step_name, 
        production_process
    from {{ ref('haohut_stg_journal_history') }}
    where wc_name not in ('Stone checking')
    group by 1,2,3
)

select
    {{ dbt_utils.generate_surrogate_key(['wc_name', 'step_name', 'production_process']) }}  as wc_key,
    *
from src