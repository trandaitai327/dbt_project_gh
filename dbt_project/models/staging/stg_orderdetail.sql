
with base as(
SELECT
    "Facility"           AS facility,
    "OrderID"            AS order_id,
    "OrderIDLine"        AS order_id_line,
    "OrderIDSubLine"     AS order_id_sub_line,
    "ItemNo"             AS item_no,
    "DrawingNo"          AS drawing_no,
    "Qty"                AS qty,
    "QtyShipped"         AS qty_shipped,
    "QtyCancelled"       AS qty_cancelled,
    "TotalStdTime"       AS total_std_time,
    "CustomerOrderID"    AS customer_order_id,
    "CustomerOrderLine"  AS customer_order_line,
    "PlannedDate"        AS planned_date,
    "FinishDate"         AS finish_date,
    "DeliveryDate"       AS delivery_date
    
FROM {{ source('raw', 'OrderDetail') }})
, temp as (select 
    base.*,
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
   from base)
select temp.*,
 case 
    when temp.loai_hang = 'Bộ' then temp.qty*4 
    else temp.qty
    end as qty_adj,
 case
    when temp.loai_hang='Bộ' then temp.qty_cancelled*4
    else temp.qty_cancelled
    end as qty_cancelled_adj
from temp