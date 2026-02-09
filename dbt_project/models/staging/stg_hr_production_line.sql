-- models/staging/stg_hr_production_line.sql
-- PURPOSE: Chuẩn hoá tên cột dữ liệu production line từ HR_tblProductionLine

with source as (
    select * 
    from {{ source('raw', 'HR_tblProductionLine') }}
),

renamed as (
    select
        "Facility"                  as facility,
        "ProductionLineID"          as production_line_id,
        "DepartmentID"              as department_id,
        "ProductionLineNameEN"      as production_line_name_en,
        "ProductionLineNameVN"      as production_line_name_vn,
        "AbbreviationName"          as abbreviation_name,
        "ProductionProcessID"        as production_process_id,
        "SiteID"                     as site_id,
        "PartID"                     as part_id,
        "CreateUser"                 as create_user,
        "CreateDate"                 as create_date,
        "LatestModifyUser"           as latest_modify_user,
        "LatestModifyTime"           as latest_modify_time,
        "StatusActive"               as status_active,
        "ShiftID"                    as shift_id,
        "AreaCode"                   as area_code,
        "IsWarehouse"                as is_warehouse,
        "IsTrainning"                as is_training,
        "IsAuto"                     as is_auto
    from source
)

select * from renamed
