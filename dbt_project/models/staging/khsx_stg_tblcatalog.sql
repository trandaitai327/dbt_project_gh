

SELECT
    --"Facility"       AS facility,
    "DrawingNo"      AS drawing_no,
    "LOP"            AS lop,
    "StdWeight"      AS std_weight,
    "TechGroup"      AS tech_group,
    "_2DDesigner"     AS designer_2d,
    "_3DDesigner"     AS designer_3d,
    "DateInput"      AS date_input
FROM {{ source('cdc', 'tblCatalog') }}
