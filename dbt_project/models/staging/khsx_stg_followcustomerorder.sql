{{ config(materialized='table')}}

with base as (
  select 
      "CustomerOrderID"  as customer_order_id ,
      "CustomerOrderLine"    as   customer_order_line ,
      "CustomerDate" as customer_date,
      "CustomerCode"   as customer_code  ,
      "LOP"  as lop ,
      "DrawingNo"  as drawing_no,
      "ItemNo" as item_no,
      "Qty" as qty ,
      "TotalWeight" as total_weight,
      "Planned" as planned_flag,
      "RequestDeliveryDate"  as request_delivery_date,
      "PackingDate" as packing_date ,
      "PlanningDate" as planning_date, 
      "InputDate" as input_date ,
      "CancelDate"  as cancel_date,
      "YearGold"  as year_gold,
      "Weight1Pcs" as weight_1pcs
  from {{ source('cdc' ,  'tblFollowCustomerOrder') }}
)
,

normalize_customercode AS
(
  SELECT *,
    case
      when customer_code = 'KYEN1' then customer_code
      when right(customer_code,1) = '1' then left(customer_code, length(customer_code)-1 )
      else customer_code 
    end as customer_code_clean,

    case 
      when planned_flag = 'false' then 'Chưa Plan'
      else 'Đã Plan' 
    end as so_progress
  FROM base
) , 


orderdetail_summary as(
  select
    customer_order_id,
    customer_order_line,
    sum(coalesce(qty_adj,0)) - sum(coalesce(qty_cancelled_adj,0)) as qty_orderdetail
  from {{ ref('khsx_stg_orderdetail') }}
  group by customer_order_id ,  customer_order_line
) ,


add_loai_hang as (

  select n.* , 
    case 
      when left(drawing_no,3)='NCB' then 'Dây máy'
      when left(drawing_no,2) in ('SC','JS','SK') then 'Bộ'
      when left(drawing_no,2) in ('EA','EH','JE','EC') then 'Bông tai'
      when left(drawing_no,2)='EK' then 'Bông tai trẻ em'
      when left(drawing_no,2)='BR' then 'Cài áo'
      when left(drawing_no,2) in ('JN','NA','NH') then 'Dây chuyền'
      when left(drawing_no,2)='NK' then 'Dây chuyền trẻ em'
      when left(drawing_no,2)='NF' then 'Dây máy'
      when left(drawing_no,2)='WR' then 'Đồng hồ dạng nhẫn'
      when left(drawing_no,2)='WB' then 'Đồng hồ dạng vòng'
      when left(drawing_no,2)='WM' then 'Đồng hồ Nam'
      when left(drawing_no,2)='KC' then 'Kiềng cổ'
      when left(drawing_no,2)='LC' then 'Lắc chân'
      when left(drawing_no,2) in ('JL','LA','LH') then 'Lắc tay'
      when left(drawing_no,2)='LF' then 'Lắc tay máy'
      when left(drawing_no,2)='LM' then 'Lắc tay Nam'
      when left(drawing_no,2)='LK' then 'Lắc tay trẻ em'
      when left(drawing_no,2) in ('JP','PA','PH','PC') then 'Mặt dây'
      when left(drawing_no,2)='PM' then 'Mặt dây Nam'
      when left(drawing_no,2)='PK' then 'Mặt dây trẻ em'
      when left(drawing_no,2) in ('JR','RA','RC','RH') then 'Nhẫn'
      when left(drawing_no,2)='RW' then 'Nhẫn cưới'
      when left(drawing_no,2)='RM' then 'Nhẫn Nam'
      when left(drawing_no,2)='RK' then 'Nhẫn trẻ em'
      when left(drawing_no,2) in ('BC','BA','BH','JB') then 'Vòng tay'
      when left(drawing_no,2)='BK' then 'Vòng tay trẻ em'
      when left(drawing_no,1)='E' then 'Bông tai'
      when left(drawing_no,1)='N' then 'Dây chuyền'
      when left(drawing_no,1)='W' then 'Đồng hồ nữ'
      when left(drawing_no,1)='L' then 'Lắc tay'
      when left(drawing_no,1)='P' then 'Mặt dây'
      when left(drawing_no,1)='R' then 'Nhẫn'
      when left(drawing_no,1)='G' then 'Quà tặng'
      when left(drawing_no,1)='B' then 'Vòng tay'
      when left(drawing_no,1)='S' then 'Bộ'
      else 'Other'
    end as loai_hang
  from normalize_customercode n
) , 



add_tiendo as (
  select
    a.*,
    od.qty_orderdetail
    -- coalesce(od.qty_orderdetail,0) as qty_orderdetail
  from add_loai_hang a
  left join orderdetail_summary od
  on a.customer_order_id = od.customer_order_id
  and  a.customer_order_line = od.customer_order_line
)
, 

final as (
  select
    a.*,
    case
      when a.so_progress='Chưa Plan' and a.loai_hang='Bộ' then a.qty*4
      when a.so_progress='Đã Plan' then coalesce(a.qty_orderdetail,a.qty)
      else a.qty 
    end as qty_adj
  from add_tiendo a
) 



select 
  * 
  from final

