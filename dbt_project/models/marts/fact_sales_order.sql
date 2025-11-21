SELECT
    fco.customer_order_id,
    fco.customer_order_line,
    fco.customer_date,
    fco.customer_code,
    fco.lop,
    fco.drawing_no,
    fco.item_no,
    fco.qty,
    fco.total_weight,
    --fco.year_gold,
    --fco.status,
    fco.request_delivery_date,
    fco.packing_date,
    fco.planning_date
    --fco.planned_flag,
    --fco.cancel_flag
    
FROM {{ ref('stg_followcustomerorder') }} AS fco