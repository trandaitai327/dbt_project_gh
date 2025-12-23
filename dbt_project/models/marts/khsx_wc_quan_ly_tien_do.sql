{{
    config(materialized='table')
}}

SELECT
    "Step"              AS step,
    "WC_name_group"     AS wc_name_group,
    "WC_name_adj"       AS wc_name_adj,
    "BOM_WC_Name"    AS bom_wc_name
FROM {{ source('raw', 'wc_quan_ly_tien_do') }}
WHERE "Step" IS NOT NULL