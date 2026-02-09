{{ config(materialized='table')}}

with src as (
    SELECT
        {{ dbt_utils.generate_surrogate_key(['employee_id']) }} AS employee_key,
        {{ dbt_utils.generate_surrogate_key(['department_id', 'department_name', 'production_process_id', 'production_line_id', 'production_line_name']) }} as department_key,
        *
    FROM {{ ref('khsx_stg_employee') }}

)
,

join_to_truong as (
    select 
        l.*,
        coalesce(r.is_leader, 0) as is_leader
    from src l
    left join {{ ref('emp_to_truong_to_pho') }} r
    on l.employee_id::int = r.emp_id::int
)

select *
from join_to_truong