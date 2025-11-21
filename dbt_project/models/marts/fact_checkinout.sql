-- with base as (
--     select * from {{ ref('stg_checkinout') }}
-- )
-- select
--     d.date_day          as date_key,
--     e.employee_key,
--     dept.department_key,
--     pl.productionline_key,
--     s.shift_key,
--     f.facility_key,

--     base.total_time,
--     base.total_ot,
--     base.p_time,
--     base.pdx_time,
--     base.b_time,
--     base.cd_time,
--     base.holiday_time,
--     base.kl_time,
--     base.kl_late,
--     base.ts_time,
--     base.off70_time,
--     base.off50_time,
--     base.ot_night,
--     base.ot_normal,
--     base.ot_sunday,
--     base.ot_holiday
-- from base
-- left join {{ ref('dim_date') }} d on d.date_day = base.checkin_date
-- left join {{ ref('dim_employee') }} e on e.employee_id = base.employee_id
-- left join {{ ref('dim_department') }} dept on dept.department_id = base.department_id
-- left join {{ ref('dim_productionline') }} pl on pl.production_line_id = base.production_line_id
-- left join {{ ref('dim_shift') }} s on s.shift_id = base.shift_id
-- left join {{ ref('dim_facility') }} f on f.facility_id = base.facility_id

with source as (
    select 
        l.*,
        r.department_key
    from {{ ref('stg_hr_checkinout') }} l 
    left join {{ ref('dim_departments') }} r 
    on l.department_id = r.department_id
    and l.department_name_vn = r.department_name
    and l.production_line_id = r.production_line_id
    and l.production_process_id = r.production_process_id
    and l.production_line_name_vn = r.production_line_name

),

add_startdate_trong_thang as (
    select
        l.*,
        CASE 
            WHEN r.start_date IS NOT NULL 
            THEN TRUE 
            ELSE FALSE 
        END AS is_startdate_in_month
    from source l 
    left join {{ ref("dim_employee") }} r 
    on l.emp_id = r.employee_id
    and l.check_in_out_date = r.start_date
), 

add_enddate_trong_thang as (
    select
        l.*,
        CASE 
            WHEN r.end_date IS NOT NULL 
            THEN TRUE 
            ELSE FALSE 
        END AS is_enddate_in_month
    from add_startdate_trong_thang l 
    left join {{ ref("dim_employee") }} r 
    on l.emp_id = r.employee_id
    and l.check_in_out_date = r.end_date - INTERVAL '1 day'  -- cần cải thiện thêm, - 1 là do có trường hợp nhân viên nghỉ ở ngày 25/10/2025 và dữ liệu chấm công của công nhân nghỉ 
    -- chỉ tới ngày 24/10/2025
)


select * from add_enddate_trong_thang



