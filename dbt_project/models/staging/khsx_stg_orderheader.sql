
with base as(
SELECT
    "Facility"       AS facility,
    
    "OrderID"        AS order_id,
    "OrderType"      AS order_type,
    "LOP"            AS lop,
    "LineID"         AS production_line_id,
    "LineName"       AS production_line_name,
    "GroupOrder"     AS group_order,
    "LastModifyDate" AS last_modify_date
FROM {{ source('raw', 'OrderHeader') }})
select {{ dbt_utils.generate_surrogate_key(['order_id']) }} AS order_key, *
from base

