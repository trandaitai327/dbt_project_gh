with base as (
    select distinct
        production_line_id   as productionline_id,
        production_line_name     as productionline_name,
        efficiency,
        department_id     as department_id
    from {{ ref('stg_department') }}
),
dept as (
    select department_key, department_id
    from {{ ref('dim_department') }}
)
select
    row_number() over (order by productionline_id) as productionline_key,
    b.productionline_id,
    b.productionline_name,
    b.efficiency,
    dept.department_key
from base b
left join dept on b.department_id = dept.department_id