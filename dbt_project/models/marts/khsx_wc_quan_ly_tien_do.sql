{{
    config(materialized='table')
}}

SELECT
    "Step"              AS step,
    "WC_name_group"     AS wc_name_group,
    "WC_name_adj"       AS wc_name_adj
FROM {{ source('raw', 'wc_quan_ly_tien_do') }}