with source as (
    select * 
    from {{ source('raw', 'viewEmplooyee') }}
),

renamed as (
    select
        "EmpID"                 as employee_id,
        "FullName"              as employee_name,
        "WorkingStatusID"       as status,
        "DateStartWork"         as start_date,
        "DateEndWork"           as end_date,           
        "Facility"              as facility_id,
        "SiteID"                as site_id,
        "ProductionProcessID"   as production_process_id,
        "DepartmentID"          as department_id,
        "ProductionLineID"      as production_line_id,
        "ProductionLineNameVN"  as production_line_name,
        "DepartmentNameVN"      as department_name
    from source
)

select *
from renamed
