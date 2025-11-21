

SELECT
    od.facility,
    od.order_id,
    od.order_id_line,
    od.order_id_sub_line,
    od.item_no,
    od.drawing_no,
    od.qty,
    od.qty_shipped,
    od.qty_cancelled,
    od.total_std_time,
    od.customer_order_id,
    od.customer_order_line,
    oh.customer_code,
    oh.date_receive,
    oh.ship_to,
    oh.invoice_to,
    oh.finish_date
FROM {{ ref('stg_orderdetail') }} AS od
LEFT JOIN {{ ref('stg_orderheader') }} AS oh
    ON od.facility = oh.facility
   AND od.order_id = oh.order_id



