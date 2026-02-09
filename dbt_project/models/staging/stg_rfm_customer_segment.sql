
-- Deduplicates the monthly output of the Python RFM segmentation pipeline.


{{ config(
    materialized = 'view'
) }}

with ranked as (

    select
        *,
        row_number() over (
            partition by customer_key, analysis_date
            order by last_modified_date desc
        ) as rn
    from {{ source('raw', 'stg_rfm_customer_segment') }}

)

select
    *
from ranked
where rn = 1
