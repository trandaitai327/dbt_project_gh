{{
    config(materialized='table')
}}

WITH
src_bag_history as (
    SELECT
        CONCAT(bag_number, '_', bag_line) as bag_history_key,
        *,
        EXTRACT(DAY FROM (date_out - date_in)) as duration_in_out,

        CAST(TO_CHAR(date_in, 'YYYYMMDD') AS INT) AS date_in_key,
        CAST(TO_CHAR(date_out, 'YYYYMMDD') AS INT) AS date_out_key

    FROM {{ ref('khsx_stg_baghistory') }}
),

joined_workcenter as (
    SELECT 
        l.*,
        r.wc_key
    FROM src_bag_history l
    LEFT JOIN {{ ref('khsx_dim_workcenter') }} r
    ON l.wc_code = r.wc_code
),

joined_worker_in as (
    SELECT 
        l.*,
        r.employee_key as worker_in_key
    FROM joined_workcenter l
    LEFT JOIN {{ ref('khsx_dim_employee') }} r
    ON l.worker_in = r.employee_id
),

joined_worker_out as (
    SELECT 
        l.*,
        r.employee_key as worker_out_key
    FROM joined_worker_in l
    LEFT JOIN {{ ref('khsx_dim_employee') }} r
    ON l.worker_out = r.employee_id
),

joined_for_worker as (
    SELECT 
        l.*,
        r.employee_key as for_worker_key
    FROM joined_worker_out l
    LEFT JOIN {{ ref('khsx_dim_employee') }} r
    ON l.for_worker = r.employee_id
),

joined_bag_production as (
    SELECT 
        l.*,
        r.bag_key
    FROM joined_for_worker l
    LEFT JOIN {{ ref('khsx_dim_bag') }} r
    ON l.bag_number = r.bag_number
),

joined_department as (
    SELECT 
        l.*,
        r.department_key
    FROM joined_bag_production l
    LEFT JOIN {{ ref('khsx_dim_employee') }} r
    ON l.for_worker = r.employee_id
)

SELECT * FROM joined_department

