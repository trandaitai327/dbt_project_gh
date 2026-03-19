{{ config(materialized = 'table') }}

with source as (
    select
        *
    from {{source("cdc", "MPDOPE")}}
),

renamed as (
    select
        "ItemNo"        as item_no,
        "Seq"           as ope_seq,
        "Structure"     as ope_structure,
        "WCCode"        as wc_code,
        "WCName"        as wc_name,
        "StdTime"       as std_time,
        "LastModifyDate"    as last_modified_date,
        "VersionProcess"    as ope_version

    from source
    where "WCName" <> 'Design'

)

select * from renamed