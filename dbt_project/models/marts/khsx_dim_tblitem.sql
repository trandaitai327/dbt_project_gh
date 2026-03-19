{{ config(materialized='table')}}

SELECT
    {{ dbt_utils.generate_surrogate_key(['item_no']) }} AS item_key,
    {{ dbt_utils.generate_surrogate_key(['drawing_no']) }} AS drawing_key,
    item_no,

item_name,

kind_type,
item_size,
net_weight,
unit,
type_code,
item_desc
FROM {{ ref('khsx_stg_tblitem') }}
where item_no is not null
