with source as (
    select 
        "Facility",
        "EmplID",
        "Name",
        "Gender",
        "Department",
        "ProductionLine",
        "BadgeNo",
        "Status",
        "StartDate",
        "UserEnrollNumber",
        "UserEffic",
        "RemainingHours",
        "JobTitle",
        "Sites",
        "ProductionProcess",
        "ProductionProcessReal",
        "EnddingDate"
    from {{ source('raw', 'Employee') }}
),

renamed as (
    select
        "Facility" as facility,
        "EmplID" as employee_id,
        "Name" as name,
        "Gender" as gender,
        "Department" as department,
        "ProductionLine" as production_line,
        "BadgeNo" as badge_no,
        "Status" as status,
        cast("StartDate" as date) as start_date,
        "UserEnrollNumber" as user_enroll_number,
        "UserEffic"  as user_efficiency,
        cast("RemainingHours" as numeric) as remaining_hours,
        "JobTitle" as job_title,
        "Sites" as site,
        "ProductionProcess" as production_process,
        "ProductionProcessReal" as production_process_real,
        cast("EnddingDate" as date) as ending_date
    from source
)

select * from renamed
