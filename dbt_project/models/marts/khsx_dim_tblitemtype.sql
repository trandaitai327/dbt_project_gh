{{ config(materialized='table')}}

SELECT
    {{ dbt_utils.generate_surrogate_key(['type_code']) }} AS type_key,
    *
FROM {{ ref('khsx_stg_tblitemtype') }}
