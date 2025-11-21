-- -- models/staging/stg_department.sql

-- with source_data as (
--     select * 
--     from {{ source('raw', 'dim_departments') }}  -- dùng seed thay vì source
-- ),

-- renamed as (
--     select
--         "DepartmentID" as department_id,
--         "DepartmentName" as department_name,
--         "ProductionProcessID" as production_process_id,
--         "ProductionLineID" as production_line_id,
--         "ProductionLine" as production_line_name,
--         "Efficiency" as efficiency,
--         "LinkDepartment" as link_department
--     from source_data
-- )

-- select * from renamed


with source_data as (
    select * 
    from {{ source('raw', 'dim_departments') }}  -- dùng seed thay vì source
),

renamed as (
    select
        "DepartmentID" as department_id,
        "DepartmentName" as department_name,
        "ProductionProcessID" as production_process_id,
        "ProductionLineID" as production_line_id,
        "ProductionLine" as production_line_name,
        "Efficiency" as efficiency,
        "LinkDepartment" as link_department
    from source_data
),

filtered as (
    select *
    from renamed
    where not (
        department_id is null
        and department_name is null
        and production_process_id is null
        and production_line_id is null
        and production_line_name is null
        and efficiency is null
        and link_department is null
    )
)

select * from filtered
