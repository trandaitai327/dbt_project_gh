{{ config(
    materialized = 'table',
    indexes = [
        {'columns': ['bag_number']},
        {'columns': ['bag_number', 'packing_date']}
    ]
)}}

with source as (
    SELECT  
        UPPER("BagNumber") as bag_number,
        "PackingDate" as packing_date
    from{{source('cdc','tblPacking')}}
    
    UNION ALL

    SELECT  
        UPPER("BagNumber"),
        "PackingDate"
    from{{source('cdc','tblPacking2026')}}

    UNION ALL

    SELECT  
        UPPER("BagNumber"),
        "PackingDate"
    from{{source('raw','tblPacking2025')}}

    UNION ALL 

    SELECT  
        UPPER("BagNumber"),
        "PackingDate"
    from{{source('raw','tblPacking2024')}}

)

select 
    distinct on (bag_number)
    * 
from source
order by bag_number, packing_date DESC  -- nếu trùng bag_number thì lấy dòng có packing_date mới nhất