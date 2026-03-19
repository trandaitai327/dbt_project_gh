{{ config(materialized='table') }}

with source as (

    select
        "CustomerCode",
        "ItemNo",
        "LOP",
        "VersionPrice",
        "Price",
        "CreatedUser",
        "Createddate",
        "LastModifyUser",
        "LastModifyDate",
        "Remark",
        "Typecode",
        "Remark1",
        "Remark2",
        "Istest",
        "PlatColor",
        "StoneColor",
        "DrawingNO"
    from {{ source('cdc', 'tblPriceFP') }}

),

renamed as (

    select
        "CustomerCode"      as customer_code,
        "ItemNo"            as item_no,
        "LOP"               as lop,
        "VersionPrice"      as version_price,
        "Price"             as price,
        "CreatedUser"       as created_user,
        "Createddate"         as created_date,
        "LastModifyUser"    as last_modify_user,
        "LastModifyDate"    as last_modify_date,
        "Remark"            as remark,
        "Typecode"          as type_code,
        "Remark1"           as remark_1,
        "Remark2"           as remark_2,
        "Istest"            as is_test,
        "PlatColor"         as plat_color,
        "StoneColor"        as stone_color,
        "DrawingNO"         as drawing_no
    from source
)

select *
from renamed
