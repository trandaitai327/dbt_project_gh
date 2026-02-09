{{ config(materialized='view') }}

with source as (

    select
        "BagNumber"
        , "CurrentBagQty"
        , "DateIN"
        , "DateInStr"
        , "Department"
        , "Isdelete"
        , "Origin"
        , "ProductionLine"
        , "ProductionProcess"
        , "Qty"
        , "Sites"
        , "StdProcess"
        , "StdTime"
        , "StoneWeight"
        , "Type"
        , "TypeName"
        , "WCName"
        , "WeightIN"
        , "WeightOut"
        , "YearGold"
        , "ordertype"
    from {{ source('raw', 'tblDailyIN') }}

),

renamed as (

    select
        "BagNumber"             as bag_number
        , "CurrentBagQty"       as current_bag_qty
        , "DateIN"              as date_in
        , "DateInStr"           as date_in_str
        , "Department"          as department
        , "Isdelete"            as is_delete
        , "Origin"              as origin
        , "ProductionLine"      as production_line
        , "ProductionProcess"   as production_process
        , "Qty"                 as qty
        , "Sites"               as sites
        , "StdProcess"          as std_process
        , "StdTime"             as std_time
        , "StoneWeight"         as stone_weight
        , "Type"                as "type"
        , "TypeName"            as type_name
        , "WCName"              as wc_name
        , "WeightIN"            as weight_in
        , "WeightOut"           as weight_out
        , "YearGold"            as year_gold
        , "ordertype"           as order_type
    from source
)

select *
from renamed