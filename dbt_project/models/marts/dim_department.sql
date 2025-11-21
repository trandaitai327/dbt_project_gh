with base as (
    select distinct
        department_id   as department_id,
        department_name as department_name,
        production_process_id as process_id
    from {{ ref('stg_department') }}
),
pp as (
    select process_key, process_id
    from {{ ref('dim_productionprocess') }}
)
select
    row_number() over (order by department_id) as department_key,
    b.department_id,
    b.department_name,
    pp.process_key
from base b
left join pp on b.process_id = pp.process_id
