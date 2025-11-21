with source as (
    SELECT  
        "BagNumber" as bag_number,
        "PackingDate" as packing_date
    from{{source('raw','tblPacking')}}
)

select * from source