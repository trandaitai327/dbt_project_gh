-- models/staging/stg_department_from_factory.sql
-- Extract distinct departments from tblViewProductivityFactory and HR tables to append to dim_departments

-- ============================================================
-- Dữ liệu từ tblViewProductivityFactory
-- ============================================================
with source as (
    select * from {{ source('raw', 'tblViewProductivityFactory') }}
),

distinct_departments_factory as (
    select distinct
        "ProductionProcessID"  as production_process_id,
        "DepartmentID"         as department_id,
        "Department"           as department_name,
        "ProductionLineID"     as production_line_id,
        "ProductionLine"       as production_line_name
    from source
    where "ProductionProcessID" is not null
      and "DepartmentID" is not null
      and "Department" is not null
      and "ProductionLineID" is not null
      and "ProductionLine" is not null
),

factory_with_link as (
    select
        production_process_id,
        department_id,
        department_name,
        production_line_id,
        production_line_name,
        -- Tạo link_department bằng cách nối chuỗi liền nhau
        concat(
            production_process_id,
            department_id,
            department_name,
            production_line_id,
            production_line_name
        ) as link_department
    from distinct_departments_factory
),

factory_with_efficiency as (
    select
        production_process_id,
        department_id,
        department_name,
        production_line_id,
        production_line_name,
        link_department,
        -- Rule tính efficiency:
        -- "KHÔNG TÍNH" nếu ProductionLine IN ('Điều phối', 'Quay Bóng', 'Sửa chữa', 'Xử lý hóa học')
        -- Còn lại: nếu ProductionProcessID = 'SX-XSX' thì "TÍNH NĂNG SUẤT", ngược lại là NULL
        case
            when upper(production_line_name) like any (array['%ĐIỀU PHỐI%', '%QUAY BÓNG%', '%SỬA CHỮA%', '%XỬ LÝ HÓA HỌC%', '%SIÊU ÂM%']) 
                then 'KHÔNG TÍNH'
            when production_process_id = 'SX-XSX' 
                then 'TÍNH NĂNG SUẤT'
            else null
        end as efficiency
    from factory_with_link
),

-- ============================================================
-- Dữ liệu từ stg_hr_production_line và stg_hr_department
-- ============================================================
hr_production_line as (
    select
        pl.production_line_id,
        pl.department_id,
        pl.production_process_id,
        pl.production_line_name_vn as production_line_name,
        dept.department_name_vn as department_name
    from {{ ref('stg_hr_production_line') }} pl
    inner join {{ ref('stg_hr_department') }} dept
        on pl.department_id = dept.department_id
        and pl.production_process_id = dept.production_process_id
    where pl.production_line_id is not null
      and pl.department_id is not null
      and pl.production_process_id is not null
      and pl.production_line_name_vn is not null
      and dept.department_name_vn is not null
),

hr_distinct as (
    select distinct
        production_process_id,
        department_id,
        department_name,
        production_line_id,
        production_line_name
    from hr_production_line
),

hr_with_link as (
    select
        production_process_id,
        department_id,
        department_name,
        production_line_id,
        production_line_name,
        -- Tạo link_department bằng cách nối chuỗi liền nhau
        concat(
            production_process_id,
            department_id,
            department_name,
            production_line_id,
            production_line_name
        ) as link_department
    from hr_distinct
),

hr_with_efficiency as (
    select
        production_process_id,
        department_id,
        department_name,
        production_line_id,
        production_line_name,
        link_department,
        -- Rule tính efficiency:
        -- "KHÔNG TÍNH" nếu ProductionLine IN ('Điều phối', 'Quay Bóng', 'Sửa chữa', 'Xử lý hóa học')
        -- Còn lại: nếu ProductionProcessID = 'SX-XSX' thì "TÍNH NĂNG SUẤT", ngược lại là NULL
        case
            when upper(production_line_name) like any (array['%ĐIỀU PHỐI%', '%QUAY BÓNG%', '%SỬA CHỮA%', '%XỬ LÝ HÓA HỌC%', '%SIÊU ÂM%']) 
                then 'KHÔNG TÍNH'
            when production_process_id = 'SX-XSX' 
                then 'TÍNH NĂNG SUẤT'
            else null
        end as efficiency
    from hr_with_link
),

-- ============================================================
-- UNION tất cả dữ liệu
-- ============================================================
combined as (
    select
        department_id,
        department_name,
        production_process_id,
        production_line_id,
        production_line_name,
        efficiency,
        link_department
    from factory_with_efficiency
    
    union
    
    select
        department_id,
        department_name,
        production_process_id,
        production_line_id,
        production_line_name,
        efficiency,
        link_department
    from hr_with_efficiency
)

select * from combined
