{{ config(materialized='view') }}

select
    "TransDate"          as "trans_date",
    "warehouse"          as "warehouse_code",
    "Location"           as "location_code",
    "ItemNo"             as "item_no",

    "BeginQty"           as "begin_qty",
    "BeginWeight"        as "begin_weight",

    "StockINQty"         as "stock_in_qty",
    "StockINWeight"      as "stock_in_weight",

    "StockOUTQty"        as "stock_out_qty",
    "StockOUTWeight"     as "stock_out_weight",

    "EndingQty"          as "ending_qty",
    "EndingWeight"       as "ending_weight",

    "Begin24KWeight"     as "begin_24k_weight",
    "StockIN24KWeight"   as "stock_in_24k_weight",
    "StockOUT24KWeight"  as "stock_out_24k_weight",
    "Ending24KWeight"    as "ending_24k_weight"

from {{ source('raw', 'tblDailyStock') }}
