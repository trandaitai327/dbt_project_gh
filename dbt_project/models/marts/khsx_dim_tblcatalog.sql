{{ config(materialized='table')}}

SELECT
    {{ dbt_utils.generate_surrogate_key(['drawing_no']) }} AS drawing_key,
    *
FROM {{ ref('khsx_stg_tblcatalog') }}
