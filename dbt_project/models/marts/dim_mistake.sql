{{ config(materialized='table') }}

select distinct
    mistake_code,
    mistake_name,
    wc_code,
    wc_name,
    easy,
    hard,
    repair_times
from {{ ref('stg_mistake') }}
