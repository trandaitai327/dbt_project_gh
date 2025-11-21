SELECT DISTINCT
    c.drawing_no,
    c.lop,
    c.std_weight,
    c.tech_group,
    c.designer_2d,
    c.designer_3d,
    c.date_input
FROM {{ ref('stg_tblcatalog') }} AS c