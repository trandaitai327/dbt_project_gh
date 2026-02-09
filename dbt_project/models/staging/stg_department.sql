-- models/staging/stg_department.sql
-- Combine data from raw.dim_departments (xlsx) and stg_department_from_factory (from database)
-- Priority: xlsx data takes precedence if duplicate exists

-- Data from xlsx (raw.dim_departments)
with source_data as (
    select * 
    from {{ source('raw', 'dim_departments') }}
),

renamed_xlsx as (
    select
        "DepartmentID" as department_id,
        "DepartmentName" as department_name,
        "ProductionProcessID" as production_process_id,
        "ProductionLineID" as production_line_id,
        "ProductionLine" as production_line_name,
        "Efficiency" as efficiency,
        "LinkDepartment" as link_department,
        1 as source_priority  -- Higher priority for xlsx data
    from source_data
),

filtered_xlsx as (
    select *
    from renamed_xlsx
    where not (
        department_id is null
        and department_name is null
        and production_process_id is null
        and production_line_id is null
        and production_line_name is null
        and efficiency is null
        and link_department is null
    )
),

-- Data from factory (tblViewProductivityFactory)
factory_data as (
    select
        department_id,
        department_name,
        production_process_id,
        production_line_id,
        production_line_name,
        efficiency,
        link_department,
        2 as source_priority  -- Lower priority for factory data
    from {{ ref('stg_department_from_factory') }}
),

-- Union all data sources
combined as (
    select * from filtered_xlsx
    union all
    select * from factory_data
),

-- Remove duplicates, keeping xlsx data (priority 1) when duplicate exists
deduplicated as (
    select
        department_id,
        department_name,
        production_process_id,
        production_line_id,
        production_line_name,
        efficiency,
        link_department
    from (
        select
            *,
            row_number() over (
                partition by link_department 
                order by source_priority
            ) as rn
        from combined
    ) ranked
    where rn = 1
)

select * from deduplicated
