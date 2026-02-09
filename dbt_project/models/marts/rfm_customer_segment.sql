{{
    config(materialized='table')
}}

SELECT
    customer_key,
    first_order_date,
    last_order_date,
    recency,
    frequency,
    monetary,
    recency_mean,
    frequency_mean,
    monetary_mean,
    recency_median,
    frequency_median,
    monetary_median,
    cluster_kmeans,
    customer_segment,
    analysis_date,
    evaluation_start_date,
    evaluation_end_date,
    last_modified_date
FROM {{ ref('stg_rfm_customer_segment') }}