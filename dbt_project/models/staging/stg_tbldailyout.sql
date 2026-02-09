{{ config(materialized='view') }}

with source as (

    select
        "BagLine"
        , "BagNumber"
        , "CurrentBagQty"
        , "DateOut"
        , "DateOutStr"
        , "Department"
        , "Isdelete"
        , "ItemNo"
        , "JobID"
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
        , "WCCode"
        , "WCName"
        , "WeightOut"
        , "YearGold"
        , "ordertype"
    from {{ source('raw', 'tblDailyOUT') }}

),

renamed as (

    select 
        "BagLine"                   as bag_line
        , "BagNumber"               as bag_number
        , "CurrentBagQty"           as current_bag_qty
        , "DateOut"                 as date_out
        , "DateOutStr"              as date_out_str
        , "Department"              as department
        , "Isdelete"                as is_delete
        , "ItemNo"                  as item_no
        , "JobID"                   as job_id
        , "Origin"                  as origin
        , "ProductionLine"          as production_line
        , "ProductionProcess"       as production_process
        , "Qty"                     as qty
        , "Sites"                   as sites
        , "StdProcess"              as std_process
        , "StdTime"                 as std_time
        , "StoneWeight"             as stone_weight
        , "Type"                    as "type"
        , "TypeName"                as type_name
        , "WCCode"                  as wc_code
        , "WCName"                  as wc_name
        , "WeightOut"               as weight_out
        , "YearGold"                as year_gold
        , "ordertype"               as order_type
    from source
)

select *
from renamed