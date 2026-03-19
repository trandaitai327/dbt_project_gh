{{ config(materialized='table')}}

with 
base as (
    SELECT
        "BagNumber"          AS bag_number,
        "OrderID"            AS order_id,
        "ItemNo"             AS item_no,
        "DrawingNo"          AS drawing_no,
        "Qty"                AS qty,
        "QtyCancelled"       AS qty_cancelled,
        "TotalStdTime"       AS total_std_time,
        "CustomerOrderID"    AS customer_order_id,
        "CustomerOrderLine"  AS customer_order_line,
        "PlannedDate"        AS planned_date,
        "FinishDate"         AS finish_date,
        "DeliveryDate"       AS delivery_date,
        "PreCastingDate"     AS sync_date_target,
        "CastingDate"        AS casting_date_target,
        "StartDate"          AS start_date,
        "LineID"             AS line_id,
        "LineName"           AS line_name
        
    FROM {{ source('cdc', 'OrderDetail') }}
), 

temp_add_loai_hang as (
    select 
        *,
        CASE
            WHEN LEFT(drawing_no, 3) = 'NCB' THEN 'Dây máy'
            WHEN LEFT(drawing_no, 2) IN ('SC','JS','SK') THEN 'Bộ'
            WHEN LEFT(drawing_no, 2) IN ('EA','EH','JE','EC') THEN 'Bông tai'
            WHEN LEFT(drawing_no, 2) = 'EK' THEN 'Bông tai trẻ em'
            WHEN LEFT(drawing_no, 2) = 'BR' THEN 'Cài áo'
            WHEN LEFT(drawing_no, 2) IN ('JN','NA','NH') THEN 'Dây chuyền'
            WHEN LEFT(drawing_no, 2) = 'NK' THEN 'Dây chuyền trẻ em'
            WHEN LEFT(drawing_no, 2) = 'NF' THEN 'Dây máy'
            WHEN LEFT(drawing_no, 2) = 'WR' THEN 'Đồng hồ dạng nhẫn'
            WHEN LEFT(drawing_no, 2) = 'WB' THEN 'Đồng hồ dạng vòng'
            WHEN LEFT(drawing_no, 2) = 'WM' THEN 'Đồng hồ Nam'
            WHEN LEFT(drawing_no, 2) = 'KC' THEN 'Kiềng cổ'
            WHEN LEFT(drawing_no, 2) = 'LC' THEN 'Lắc chân'
            WHEN LEFT(drawing_no, 2) IN ('JL','LA','LH') THEN 'Lắc tay'
            WHEN LEFT(drawing_no, 2) = 'LF' THEN 'Lắc tay máy'
            WHEN LEFT(drawing_no, 2) = 'LM' THEN 'Lắc tay Nam'
            WHEN LEFT(drawing_no, 2) = 'LK' THEN 'Lắc tay trẻ em'
            WHEN LEFT(drawing_no, 2) IN ('JP','PA','PH','PC') THEN 'Mặt dây'
            WHEN LEFT(drawing_no, 2) = 'PM' THEN 'Mặt dây Nam'
            WHEN LEFT(drawing_no, 2) = 'PK' THEN 'Mặt dây trẻ em'
            WHEN LEFT(drawing_no, 2) IN ('JR','RA','RC','RH') THEN 'Nhẫn'
            WHEN LEFT(drawing_no, 2) = 'RW' THEN 'Nhẫn cưới'
            WHEN LEFT(drawing_no, 2) = 'RM' THEN 'Nhẫn Nam'
            WHEN LEFT(drawing_no, 2) = 'RK' THEN 'Nhẫn trẻ em'
            WHEN LEFT(drawing_no, 2) IN ('BC','BA','BH','JB') THEN 'Vòng tay'
            WHEN LEFT(drawing_no, 2) = 'BK' THEN 'Vòng tay trẻ em'
            WHEN LEFT(drawing_no, 1) = 'E' THEN 'Bông tai'
            WHEN LEFT(drawing_no, 1) = 'N' THEN 'Dây chuyền'
            WHEN LEFT(drawing_no, 1) = 'W' THEN 'Đồng hồ nữ'
            WHEN LEFT(drawing_no, 1) = 'L' THEN 'Lắc tay'
            WHEN LEFT(drawing_no, 1) = 'P' THEN 'Mặt dây'
            WHEN LEFT(drawing_no, 1) = 'R' THEN 'Nhẫn'
            WHEN LEFT(drawing_no, 1) = 'G' THEN 'Quà tặng'
            WHEN LEFT(drawing_no, 1) = 'B' THEN 'Vòng tay'
            WHEN LEFT(drawing_no, 1) = 'S' THEN 'Bộ'
            ELSE 'Other'
        END AS loai_hang
   from base
),

temp_add_qty_adj as (
    select *,
    case 
        when loai_hang = 'Bộ' then qty*4 
        else qty
        end as qty_adj,
    case
        when loai_hang='Bộ' then qty_cancelled*4
        else qty_cancelled
        end as qty_cancelled_adj
    from temp_add_loai_hang
),

temp_add_origin as (
    select 
        t.*, 
        b.origin, b.wc_name, b.last_job_date, b.source, b.line_wax,
        b.is_in_bagheader, b.type, current_worker_name, b.worker_team, b.year_gold,
        b.lop, b.customer_code
    from temp_add_qty_adj t
    right join {{ ref("stg_bagheader")}} b -- bag_number có origin=SalesOrder
    on t.bag_number = b.bag_number
),

temp_add_packing_date as (
    select t.*, b.packing_date
    from temp_add_origin t
    left join {{ ref("khsx_stg_tblpacking")}} b 
    on t.bag_number = b.bag_number
),

temp_add_invoice_date as (
    select t.*, b.invoice_date
    from temp_add_packing_date t
    left join {{ ref("khsx_stg_tblinvoice")}} b 
    on t.bag_number = b.bag_number
)

select 
    UPPER(TRIM(bag_number)) as bag_number,
    origin,
    order_id,
    item_no,
    customer_order_id,
    customer_order_line,
    delivery_date,
    CAST(packing_date AS DATE) AS packing_date,
    CAST(invoice_date AS DATE) AS invoice_date,
    CAST(planned_date AS DATE) AS planned_date,
    CAST(finish_date AS DATE) AS finish_date,
    CAST(last_job_date AS DATE) AS last_job_date,
    CAST(sync_date_target AS DATE) AS sync_date_target,
    CAST(casting_date_target AS DATE) AS casting_date_target,
    
    qty,
    total_std_time,
    qty_adj,
    qty_cancelled,
    qty_cancelled_adj,
    loai_hang AS catagory,
    wc_name,
    start_date,
    source,
    is_in_bagheader,
    type,
    current_worker_name,
    line_name,
    worker_team,
    line_wax,
    year_gold,
    lop,
    customer_code
from temp_add_invoice_date
