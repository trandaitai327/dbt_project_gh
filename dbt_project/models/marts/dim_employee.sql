with base as (
    select * from {{ ref('stg_employee') }}
)
select
    row_number() over (order by employee_id) as employee_key,
    employee_id,
    employee_name,
    gender,
    job_title,
    badge_no,
    status,
    start_date,
    end_date,
    facility_id,
    site_id,
    production_process,
    production_process_real
from base
