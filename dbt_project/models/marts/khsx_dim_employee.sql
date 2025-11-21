{{ config(materialized='table')}}

SELECT
    {{ dbt_utils.generate_surrogate_key(['employee_id']) }} AS employee_key,
    {{ dbt_utils.generate_surrogate_key(['department_id', 'department_name', 'production_process_id', 'production_line_id', 'production_line_name']) }} as department_key,
    *
FROM {{ ref('khsx_stg_employee') }}
