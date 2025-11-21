{{ config(materialized = 'table') }}

SELECT
    order_id,
    MAX(production_duration_days) AS max_production_duration_days,
    SUM(qty_adj) AS po_qty_adj, 
    MIN(finish_date) AS min_finish_date,
    MAX(plan_to_invoice_day_diff) AS max_plan_to_invoice_day_diff, 
    --
    CASE
        WHEN SUM(CASE WHEN is_in_bagheader = 'WIP' THEN 1 ELSE 0 END) > 0 
            THEN 'WIP' -- chỉ cần con một bag trong WIP thì order đó được xem là WIP
        ELSE 'Done'
    END AS is_order_in_bagheader

FROM {{ ref('khsx_dim_bag') }}
where is_bag_noi_bo ='N' 

GROUP BY order_id

