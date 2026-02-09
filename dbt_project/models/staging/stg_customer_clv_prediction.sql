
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
    from {{ source('raw', 'customer_clv_prediction') }}

)

select
    customer_key,
    analysis_date,
    evaluation_start_date,
    evaluation_end_date,
    t,
    recency,
    frequency,
    monetary_value,
    predicted_purchases,
    expected_avg_value,
    clv,
    last_modified_date
from ranked
where rn = 1
