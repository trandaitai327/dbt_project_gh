

SELECT
    "Facility"       AS facility,
    "OrderID"        AS order_id,
    "CustomerCode"   AS customer_code,
    "DateReceive"    AS date_receive,
    "ShipTo"         AS ship_to,
    "InvoiceTo"      AS invoice_to,
    "FinishDate"     AS finish_date
FROM {{ source('raw', 'OrderHeader') }}
