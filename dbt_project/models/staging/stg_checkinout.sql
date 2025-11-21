with source as (
    select * from {{ source('raw', 'HR_tblViewCheckINOut') }}
),
renamed as (
    select
        "CheckInOutDate"   as checkin_date,
        "EmpID"            as employee_id,
        "DepartmentID"     as department_id,
        "ProductionLineID" as production_line_id,
        "Facility"         as facility_id,
        "ShiftID"          as shift_id,

        "TotalTime"        as total_time,
        "TotalOT"          as total_ot,
        "P"                as p_time,
        "PDX"              as pdx_time,
        "B"                as b_time,
        "CD"               as cd_time,
        "Holiday"          as holiday_time,
        "KL"               as kl_time,
        "KLLate"           as kl_late,
        "TS"               as ts_time,
        "Off70"            as off70_time,
        "Off50"            as off50_time,

        "OTNight"          as ot_night,
        "OT"               as ot_normal,
        "OTSun"            as ot_sunday,
        "OTHoliday"        as ot_holiday
    from source
)
select * from renamed
