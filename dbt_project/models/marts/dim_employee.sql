with base as (
    select * from {{ ref('stg_employee') }}
)
,
stg as (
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
)
,

join_to_truong as (
    select 
        l.*,
        coalesce(r.is_leader, 0) as is_leader
    from stg l
    left join {{ ref('emp_to_truong_to_pho') }} r
    on l.employee_id::int = r.emp_id::int
)

select *
from join_to_truong
