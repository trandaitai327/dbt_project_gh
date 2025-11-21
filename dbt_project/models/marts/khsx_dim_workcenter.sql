{{ config(materialized='table')}}

SELECT
    {{ dbt_utils.generate_surrogate_key(['wc_code']) }} AS wc_key,
    *
FROM {{ ref('khsx_stg_workcenter') }}
