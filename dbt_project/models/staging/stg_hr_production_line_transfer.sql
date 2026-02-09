-- models/staging/stg_hr_production_line_transfer.sql
-- PURPOSE: Chuẩn hoá tên cột dữ liệu transfer production line từ HR_tblProductionLineTransfer
-- 
-- Logic tiền xử lý:
-- - Nếu transfer có to_date = NULL, tính tháng năng suất dựa vào from_date
-- - Tháng năng suất: từ ngày 25 tháng trước đến ngày 24 tháng hiện tại
--   + Nếu from_date >= ngày 25: tháng năng suất = tháng hiện tại + 1
--   + Nếu from_date < ngày 25: tháng năng suất = tháng hiện tại
-- - Fill to_date = ngày 24 của tháng năng suất đó

with source as (
    select * 
    from {{ source('raw', 'HR_tblProductionLineTransfer') }}
),

renamed as (
    select
        "Id"                        as id,
        "Status"                    as status,
        "TypeTransfer"             as type_transfer,
        "Facility"                  as facility,
        "SiteID"                    as site_id,
        "EmpID"                     as emp_id,
        "FromDate"                  as from_date,
        "ToDate"                    as to_date,
        "ProductionLineFromID"      as production_line_from_id,
        "ProductionLineToID"        as production_line_to_id,
        "DepartmentFromID"          as department_from_id,
        "DepartmentToID"            as department_to_id,
        "ProductionProcessFromID"   as production_process_from_id,
        "ProductionProcessToID"     as production_process_to_id,
        "Manager"                    as manager,
        "ManagerApproved"           as manager_approved,
        "ShiftToID"                 as shift_to_id,
        "ShiftFromID"               as shift_from_id,
        "Note"                      as note,
        "CreateUser"                as create_user,
        "CreateDate"                as create_date,
        "LatestModifyUser"          as latest_modify_user,
        "LatestModifyTime"          as latest_modify_time,
        "HRUser"                    as hr_user,
        "HRDate"                    as hr_date,
        "TypeTranning"              as type_training
    from source
),

-- Tính tháng năng suất và ngày cuối tháng năng suất cho các transfer có to_date = NULL
-- Tháng năng suất: từ ngày 25 tháng trước đến ngày 24 tháng hiện tại
with_productivity_month as (
    select
        *,
        -- Tính tháng năng suất dựa vào from_date
        case
            when extract(day from from_date) >= 25
                then date_trunc('month', from_date) + interval '1 month'
            else date_trunc('month', from_date)
        end as productivity_month_start,
        -- Ngày cuối tháng năng suất = ngày 24 của tháng năng suất
        case
            when extract(day from from_date) >= 25
                then (date_trunc('month', from_date) + interval '1 month' + interval '23 days')::date
            else (date_trunc('month', from_date) + interval '23 days')::date
        end as productivity_month_end_date
    from renamed
),

-- Tự động fill to_date nếu NULL dựa vào tháng năng suất
with_filled_to_date as (
    select
        id,
        status,
        type_transfer,
        facility,
        site_id,
        emp_id,
        from_date,
        -- Nếu to_date = NULL, fill = ngày cuối tháng năng suất (ngày 24)
        -- Nếu to_date đã có giá trị, giữ nguyên
        coalesce(to_date, productivity_month_end_date) as to_date,
        production_line_from_id,
        production_line_to_id,
        department_from_id,
        department_to_id,
        production_process_from_id,
        production_process_to_id,
        manager,
        manager_approved,
        shift_to_id,
        shift_from_id,
        note,
        create_user,
        create_date,
        latest_modify_user,
        latest_modify_time,
        hr_user,
        hr_date,
        type_training
    from with_productivity_month
)

-- Chỉ giữ lại những dòng có đủ from_date và to_date sau xử lý
select *
from with_filled_to_date
where to_date is not null
