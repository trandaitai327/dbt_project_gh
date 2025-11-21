with base as (
    select distinct
        department_id   as department_id,
        department_name as department_name,
        production_process_id,
        link_department,
        production_line_id,
        production_line_name,
        efficiency 
    from {{ ref('stg_department') }}
)

select
    {{ dbt_utils.generate_surrogate_key(['department_id', 'department_name', 'production_process_id', 'production_line_id', 'production_line_name']) }} as department_key,
    department_id,
    department_name,
    production_process_id, 
    production_line_id,
    production_line_name,
    efficiency
from base 












