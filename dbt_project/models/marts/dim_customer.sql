{{ config(materialized='table') }}

SELECT DISTINCT
    customer_code
FROM {{ ref('stg_followcustomerorder') }}
WHERE customer_code IS NOT NULL
