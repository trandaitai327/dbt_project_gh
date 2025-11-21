with source as (
    select * 
    from {{ ref('stg_employee_mistake') }}
)

select
    employee_id,
    name,
    gender,
    department,
    production_line,
    job_title,
    site,
    production_process,
    production_process_real,
    start_date,
    ending_date,
    status
from source
