{{
    config(materialized='table')
}}

SELECT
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
FROM {{ ref('stg_customer_clv_prediction') }}