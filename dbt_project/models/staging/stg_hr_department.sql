-- models/staging/stg_hr_department.sql
-- PURPOSE: Chuẩn hoá tên cột dữ liệu department từ HR_tblDepartment

with source as (
    select * 
    from {{ source('raw', 'HR_tblDepartment') }}
),

renamed as (
    select
        "Facility"                  as facility,
        "DepartmentID"              as department_id,
        "DepartmentNameEN"          as department_name_en,
        "DepartmentNameVN"          as department_name_vn,
        "AbbreviationName"          as abbreviation_name,
        "ProductionProcessID"       as production_process_id,
        "SiteID"                     as site_id,
        "StatusActive"               as status_active,
        "AreaCode"                   as area_code,
        "OT"                         as ot,
        "Line"                       as line,
        "LineWax"                    as line_wax,
        "IsDeleted"                  as is_deleted,
        "CreateUser"                 as create_user,
        "CreateDate"                 as create_date,
        "LatestModifyUser"           as latest_modify_user,
        "LatestModifyTime"           as latest_modify_time,
        "IsAuto"                     as is_auto,
        "IsFactory"                  as is_factory
    from source
)

select * from renamed
