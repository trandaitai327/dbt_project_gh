WITH 
src_tblitemtype as (
    SELECT
        "Facility" as facility,
        "TypeCode" as type_code,
        "TypeName" as type_name,
        "ETypeName" as en_type_name,
        "KindItem" as kind_item
    FROM {{ source("raw", "tblItemType") }}
)

SELECT * FROM src_tblitemtype