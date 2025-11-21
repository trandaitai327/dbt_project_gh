SELECT DISTINCT
    fco.item_no,
    fco.drawing_no,
    c.lop,
    c.std_weight,
    c.tech_group,
    c.designer_2d,
    c.designer_3d
FROM {{ ref('stg_followcustomerorder') }} AS fco
LEFT JOIN {{ ref('stg_tblcatalog') }} AS c
    ON fco.drawing_no = c.drawing_no
WHERE fco.item_no IS NOT NULL