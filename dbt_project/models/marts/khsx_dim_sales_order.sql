{{ config(
    materialized = 'table'
) }}

WITH source AS (
    SELECT
        customer_order_id,
        customer_order_line,
        customer_date,
        request_delivery_date,
        customer_code,
        drawing_no,
        item_no,
        lop,
        qty,
        qty_adj,
        loai_hang,
        qty_orderdetail,
        so_progress,
        total_weight,
        planned_flag
    FROM {{ ref('khsx_stg_followcustomerorder') }}
),

dim_customer AS (
    SELECT
        customer_key,
        customer_code
    FROM {{ ref('khsx_dim_customer') }}
),

final AS (
    SELECT
        -- Generate SalesOrderLineKey as "orderID_orderLine"
        CONCAT(customer_order_id, '_', customer_order_line) AS sales_order_line_key,

        -- Lookup customer_key from dim_customer by customer_code
        dc.customer_key,

        -- Convert dates to YYYYMMDD integer format for date_key references
        CAST(TO_CHAR(customer_date, 'YYYYMMDD') AS INT) AS date_customer_order_key,
        CAST(TO_CHAR(request_delivery_date, 'YYYYMMDD') AS INT) AS date_request_delivery_key,
        request_delivery_date::date AS request_delivery_date,
        -- Fact attributes
        customer_order_id,
        customer_order_line,
        s.customer_code,
        customer_date,
        drawing_no,
        item_no,
        total_weight,
        lop,
        qty AS qty_so,
        qty_adj,
        loai_hang AS catagory,
        qty_orderdetail,
        so_progress,
        planned_flag AS has_production_order,

        -- not_plan_month_year: M/YYYY format if so_progress = 'Chưa Plan', else NULL
        CASE
            WHEN so_progress = 'Chưa Plan' THEN TO_CHAR(customer_date, 'FMMM/YYYY')
            ELSE NULL
        END AS not_plan_month_year,

        -- Metadata
        current_timestamp AS last_modified_date
    FROM source s
    LEFT JOIN dim_customer dc 
        ON s.customer_code = dc.customer_code
)

SELECT * FROM final
