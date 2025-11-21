with source as (
    SELECT  
        "BagNumber" as bag_number,
        "InvoiceDate" as invoice_date
    from{{source('raw','tblInvoice')}}
)

select * from source