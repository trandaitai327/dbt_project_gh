SELECT
"Facility" as facility,
"LOP" as lop,
"YearGold" as year_gold,
"MetalType" as metal_type,
"MetalRate" as metal_rate,
"ColorofGold" as colorof_gold
FROM {{ source('raw', 'tblLOP') }} 
