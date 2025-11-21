{{ config(
    materialized = 'view'
) }}

-- ============================================================
-- MODEL: stg_hr_checkinout
-- PURPOSE: Chuẩn hoá tên cột dữ liệu check-in/out từ HR_tblViewCheckINOut
-- ============================================================

with source as (
    select *
    from {{ source('raw', 'HR_tblViewCheckINOut') }}
),

renamed as (
    select
        "Facility"              as facility,
        "CheckInOutDate"        as check_in_out_date,
        "CheckINOutDateStr"     as check_in_out_date_str,
        "CheckInOutDay"         as check_in_out_day,
        "EmpID"                 as emp_id,
        "FullName"              as full_name,
        "SitesID"               as site_id,
        "ProductionProcessID"   as production_process_id,
        "DepartmentID"          as department_id,
        "DepartmentNameEN"      as department_name_en,
        "DepartmentNameVN"      as department_name_vn,
        "ProductionLineID"      as production_line_id,
        "ProductionLineNameEN"  as production_line_name_en,
        "ProductionLineNameVN"  as production_line_name_vn,
        "ShiftID"               as shift_id,
        "DateStartWork"         as date_start_work,
        "DateEndWork"           as date_end_work,
        "WorkerLate"            as worker_late,
        "ForgotCheckINOUT"      as forgot_check_in_out,
        "MaternityType"         as maternity_type,
        "ChildRearingRegime"    as child_rearing_regime,
        "OnTrip"                as on_trip,
        "TimeMinStr"            as time_min_str,
        "Time1"                 as time1,
        "Time2"                 as time2,
        "TimeMaxStr"            as time_max_str,
        "CheckTime"             as check_time,
        "TotalTime"             as total_time,
        "TotalOT"               as total_ot,
        "P"                     as p,
        "PDX"                   as pdx,
        "B"                     as b,
        "CD"                    as cd,
        "Holiday"               as holiday,
        "KL"                    as kl,
        "KLLate"                as kl_late,
        "TS"                    as ts,
        "Off70"                 as off_70,
        "Off50"                 as off_50,
        "OTNight"               as ot_night,
        "OT"                    as ot,
        "OTSun"                 as ot_sun,
        "OTHoliday"             as ot_holiday,
        "StatusCheckINOUT"      as status_check_in_out,
        "Blocked"               as blocked,
        "BlockedDate"           as blocked_date,
        "BlockedUser"           as blocked_user,
        "InputDate"             as input_date,
        "InputUser"             as input_user,
        "Remarks"               as remarks,
        "IsOT"                  as is_ot,
        "OverType"              as over_type,
        "IsHolyday"             as is_holiday,
        "IsTimeOff"             as is_time_off,
        "IsQuit"                as is_quit,
        "OTHour"                as ot_hour,
        "TimeOffMax"            as time_off_max,
        "TimeOffMin"            as time_off_min,
        "Note"                  as note,
        "IsOTNight"             as is_ot_night,
        "IsEdit"                as is_edit,
        "OTNightHour"           as ot_night_hour,
        "InLate"                as in_late,
        "VS"                    as vs,
        "OTHourDefault"         as ot_hour_default,
        "IsSoon"                as is_soon,
        "IsTrainning"           as is_training,
        "IsCompanion"           as is_companion,
        "WorkingHour"           as working_hour
    from source
)

select *
from renamed
