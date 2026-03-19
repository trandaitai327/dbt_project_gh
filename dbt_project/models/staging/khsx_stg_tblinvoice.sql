with 

source as (
    SELECT
        "Facility"              as facility,
        "Sites"                 as sites,
        "Customer"              as customer,
        "OrderNumber"           as order_number,  
        UPPER("BagNumber")      as bag_number,  --lưu ý, phải upper case tất cả các bảng từ raw có BagNumber
        "StatusInvoice"         as status_invoice,
        "DrawingNo"             as drawing_no,
        "Qty"                   as invoice_qty,
        "Lop"                   as lop,
        "YearGold"              as year_gold,
        "SetNo"                 as set_no,
        "BillNo"                as bill_no,
        "ItemNo"                as item_no,
        "ItemType"              as item_type,
        "ItemTypeName"          as item_type_name,
        "Origin"                as origin,
        "Remark"                as remark,
        "OrderNo"               as order_no,
        "BillDate"              as bill_date,
        "ShipDate"              as ship_date,
        "InvoiceDate"           as invoice_date,
        "SizeItem"              as size_item,
        "stdPrice"              as std_price,
        "Price1Pcs"             as price_1pcs,
        "ReturnQty"             as return_qty,
        "RemarkOrder"           as remark_order,
        "StdCustomer"           as std_customer,
        "StdFormular"           as std_formular,
        "WorkerInput"           as worker_input,
        "CustomerPO"            as customer_po,
        "CustomerItem"          as customer_item,
        "NumberSeries"          as number_series,
        "RemarkDetail"          as remark_detail,
        "LastWeight"            as last_weight,
        "Weight"                as weight,
        "MetalWeight"           as metal_weight,
        "StoneWeight"           as stone_weight,
        "NotMetalWeight"        as not_metal_weight,
        "StoneWeight1pcs"       as stone_weight_1pcs,
        "DiscountPrice1Pcs"     as discount_price_1pcs,
        "ProductionProcess"     as production_process,
        "ReturnWeight"          as return_weight,
        "ReturnMetalWeight"     as return_metal_weight,
        "ReturnStoneWeight"     as return_stone_weight,
        "InputDate"             as input_date     
    from{{source('cdc','tblInvoice')}}
),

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
  from source n
),

add_invoice_qty_adj as (
    select
        c.*,
        case
            when c.loai_hang = 'Bộ' then invoice_qty * 4
            else invoice_qty
        end as invoice_qty_adj
    from add_loai_hang c
)

select * from add_invoice_qty_adj