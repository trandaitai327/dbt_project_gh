WITH 
src_tblitemtype as (
    SELECT
        'TypeCode' as type_code,
        'TypeName' as type_name,
        'ETypeName' as en_type_name
    FROM {{ source("raw", "tblItemType") }}
)

SELECT * FROM src_tblitemtype