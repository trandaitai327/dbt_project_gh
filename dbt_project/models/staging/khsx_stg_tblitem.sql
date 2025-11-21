with Item as (
SELECT
    "Facility" AS facility,
    "ItemNo" AS item_no,
    "DrawingNo" AS drawing_no,
    "ItemName" AS item_name,
    "ItemNameVN" AS item_name_vn,
    "ItemDesc" AS item_desc,
    "TypeCode" AS type_code,
    "KindType" AS kind_type,
    "ItemSize" AS item_size,
    "LOP" AS lop,
    "TechGroup" AS tech_group,
    "Designer2D" AS designer_2d,
    "Designer3D" AS designer_3d,
    "Price" AS price,
    "Unit" AS unit,
    "NetWeight" AS net_weight,
    "MaterialName" AS material_name,
    "ShapeName" AS shape_name,
    "CollectionName" AS collection_name,
    "ManufacturingMethodName" AS manufacturing_method_name,
    "CreatedDate" AS created_date,
    "LastModifyDate" AS last_modify_date
FROM {{ source('raw', 'tblItem') }}
)
,
unique_item as (
    SELECT 
distinct item_no
FROM {{ ref('khsx_stg_orderdetail') }}
)

SELECT 
l.item_no,
r.drawing_no,
r.item_name,
--r.item_name_vn,
r.kind_type,
r.item_size,
r.net_weight,
r.unit,
r.type_code,
r.item_desc
--r.price
FROM unique_item l
left join Item r
on l.item_no = r.item_no
