{{ config(materialized='view') }}

with source as (
    select * from {{ source('raw', 'tblMistake') }}
)
select
    "MistakeCode"     as mistake_code,
    "WCCode"          as wc_code,
    "WCName"          as wc_name,
    "MistakeName"     as mistake_name,
    "Easy"            as easy,
    "Hard"            as hard,
    "RepairTimes"     as repair_times
from source
