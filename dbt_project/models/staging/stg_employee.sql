with source as (
    select * 
    from {{ source('raw', 'Employee') }}
),

renamed as (
    select
        "EmplID"                as employee_id,
        "Name"                  as employee_name,
        "Gender"                as gender,
        "JobTitle"              as job_title,
        "BadgeNo"               as badge_no,
        "Status"                as status,
        "StartDate"             as start_date,
        "EnddingDate"           as end_date,           
        "Facility"              as facility_id,
        "Sites"                 as site_id,
        "ProductionProcess"     as production_process,
        "ProductionProcessReal" as production_process_real
    from source
)

select *
from renamed
