with source as (
    SELECT
        "OrderNumber" as order_number,  
        UPPER("BagNumber") as bag_number,  --lưu ý, phải upper case tất cả các bảng từ raw có BagNumber
        "InvoiceDate" as invoice_date
    from{{source('raw','tblInvoice')}}
)

select * from source