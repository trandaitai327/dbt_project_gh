with params as (
    select
        '20250101'::text as frm_date
        , to_char(current_date - interval '1 day', 'YYYYMMDD') as to_date
),

---------------------- JOB OUT ----------------------
job_out as (
    select
        -- to_char(date_out, 'DD/MM/YYYY') as date_out
        cast(date_out as date)
        , sites
        , production_process
        , wc_name
        , std_process
        , type_name
        , department
        , production_line
        , bag_number
        , cast(sum(qty) as int) as total_qty
        , cast(sum(weight_out) as numeric(20,4)) as total_weight
        , cast(sum((weight_out - stone_weight) * year_gold / 99.99) as numeric(20,4)) as total_weight_24k
        , sum(coalesce(std_time * current_bag_qty, 0)) as std_time
        , cast(sum(stone_weight) as numeric(20,4)) as stone_weight
        , cast(sum(weight_out - stone_weight) as numeric(20,4)) as metal_weight
    from {{ ref('stg_tbldailyout') }} t, params p
    where
        to_char(date_out, 'YYYYMMDD') between p.frm_date and p.to_date
        and origin = 'SalesOrder'
        and order_type in ('P', 'T')
        and type in ('JOB')
        and year_gold > 0
        and is_delete is null
    group by
        -- to_char(date_out, 'DD/MM/YYYY')
        cast(date_out as date)
        , sites
        , production_process
        , wc_name
        , std_process
        , type_name
        , department
        , production_line 
        , bag_number      

),

---------------------- PLANNING IN ----------------------
planning_in as (
    select
        -- to_char(date_in, 'DD/MM/YYYY')
        cast(date_in as date)
        , sites
        , production_process
        , wc_name
        , std_process
        , type_name
        , department
        , production_line
        , bag_number
        , cast(sum(qty) as int)
        , cast(sum(weight_out) as numeric(20,4))
        , cast(sum(weight_out * year_gold / 99.99) as numeric(20,4))
        , sum(coalesce(std_time, 0) * current_bag_qty)
        , cast(sum(stone_weight) as numeric(20,4))
        , cast(sum(weight_out - stone_weight) as numeric(20,4))
    from {{ ref('stg_tbldailyin') }} t, params p
    where
        to_char(date_in, 'YYYYMMDD') between p.frm_date and p.to_date
        and origin = 'SalesOrder'
        and order_type in ('P', 'T')
        and type in ('PLA')
        and year_gold > 0
        and is_delete is null
    group by
        -- to_char(date_in, 'DD/MM/YYYY')
        cast(date_in as date)
        , sites
        , production_process
        , wc_name
        , std_process
        , type_name
        , department
        , production_line
        , bag_number

),

---------------------- WAX OUT ----------------------
wax_out as (
    select
        -- to_char(date_out, 'DD/MM/YYYY')
        cast(date_out as date)
        , sites
        , production_process
        , wc_name
        , std_process
        , type_name
        , department
        , production_line
        , bag_number
        , cast(sum(qty) as int)
        , cast(sum(weight_out) as numeric(20,4))
        , cast(sum(weight_out * year_gold / 99.99) as numeric(20,4))
        , sum(coalesce(std_time, 0) * current_bag_qty)
        , cast(sum(stone_weight) as numeric(20,4))
        , cast(sum(weight_out - stone_weight) as numeric(20,4))
    from {{ ref('stg_tbldailyout') }} t, params p
    where
        to_char(date_out, 'YYYYMMDD') between p.frm_date and p.to_date
        and origin = 'SalesOrder'
        and order_type in ('P', 'T')
        and type in ('TRA')
        and wc_name in ('Wax setting', 'Wax injection', 'Wax tree', 'CNC')
        and year_gold > 0
        and is_delete is null
    group by
        -- to_char(date_out, 'DD/MM/YYYY')
        cast(date_out as date)
        , sites
        , production_process
        , wc_name
        , std_process
        , type_name
        , department
        , production_line
        , bag_number       

),

---------------------- PACKING ----------------------
packing as (
    select
        -- to_char(date_in, 'DD/MM/YYYY')
        cast(date_in as date)
        , sites
        , production_process
        , wc_name
        , std_process
        , type_name
        , department
        , production_line
        , bag_number
        , cast(sum(qty) as int)
        , cast(sum(weight_in) as numeric(20,4))
        , cast(sum((weight_in - stone_weight) * year_gold / 99.99) as numeric(20,4))
        , sum(coalesce(std_time, 0) * current_bag_qty)
        , cast(sum(stone_weight) as numeric(20,4))
        , cast(sum(weight_in - stone_weight) as numeric(20,4))
    from {{ ref('stg_tbldailyin') }} t, params p
    where
        to_char(date_in, 'YYYYMMDD') between p.frm_date and p.to_date
        and origin = 'SalesOrder'
        and order_type = 'P'
        and type in ('PCK')
        and year_gold > 0
        and is_delete is null
    group by 
        -- to_char(date_in, 'DD/MM/YYYY')
        cast(date_in as date)
        , sites
        , production_process
        , wc_name
        , std_process
        , type_name
        , department
        , production_line
        , bag_number
)

,

-- ---------------------- FOLLOW CUSTOMER ORDER ----------------------
follow_customer_order as (

    with base as (
        select distinct
            tc.*,
            it.type_name
        from {{ ref('khsx_stg_followcustomerorder') }} tc
        join {{ ref('khsx_stg_tblitem') }} i 
          on tc.drawing_no = i.drawing_no
        join {{ ref('khsx_stg_tblitemtype') }} it 
          on 
        --   i.facility = it.facility and 
          i.type_code = it.type_code
        join params p on TRUE
        where
            to_char(tc.input_date, 'YYYYMMDD') between p.frm_date and p.to_date
            and it.kind_item = 'FP'
            and i.kind_type = 'FP'
            and tc.year_gold > 0
    ),


    calc AS (
        select
            -- to_char(a.input_date, 'DD/MM/YYYY') as date_out,
            cast(a.input_date as date) as date_out,
            ''::text as sites,
            ''::text as production_process,
            'CustomerOrder'::text as wc_name,
            0::int as std_process,
            a.type_name,
            ''::text as department,
            ''::text as production_line,
            bag_number,

            ------------------------------------------------
            -- TOTAL QTY
            ------------------------------------------------
            case
                when coalesce(b.order_id,'') = '' and left(a.drawing_no,1) = 'S'  then cast(sum(a.qty * 4) as int)
                when coalesce(b.order_id,'') = '' and left(a.drawing_no,2) = 'JS' then cast(sum(a.qty * 4) as int)
                when coalesce(b.order_id,'') = ''                                 then cast(sum(a.qty) as int)

                when coalesce(b.order_id,'') <> '' and left(a.drawing_no,1) = 'S'  then cast(sum(b.qty * 4) as int)
                when coalesce(b.order_id,'') <> '' and left(a.drawing_no,2) = 'JS' then cast(sum(b.qty * 4) as int)
                else cast(sum(b.qty) as int)
            end as total_qty,

            ------------------------------------------------
            -- TOTAL WEIGHT
            ------------------------------------------------
            case
                when coalesce(b.order_id,'') = '' and left(a.drawing_no,1) = 'S'  then cast(sum(a.qty * 4 * a.weight_1pcs) as numeric(20,4))
                when coalesce(b.order_id,'') = '' and left(a.drawing_no,2) = 'JS' then cast(sum(a.qty * 4 * a.weight_1pcs) as numeric(20,4))
                when coalesce(b.order_id,'') = ''                                 then cast(sum(a.qty * a.weight_1pcs) as numeric(20,4))

                when coalesce(b.order_id,'') <> '' and left(a.drawing_no,1) = 'S'  then cast(sum(b.qty * 4 * a.weight_1pcs) as numeric(20,4))
                when coalesce(b.order_id,'') <> '' and left(a.drawing_no,2) = 'JS' then cast(sum(b.qty * 4 * a.weight_1pcs) as numeric(20,4))
                else cast(sum(b.qty * a.weight_1pcs) as numeric(20,4))
            end as total_weight,

            ------------------------------------------------
            -- TOTAL WEIGHT 24K
            ------------------------------------------------
            case
                when coalesce(b.order_id,'') = '' and LEFT(a.drawing_no,1) = 'S'  then cast(sum(a.qty * 4 * a.weight_1pcs * a.year_gold / 99.99) as numeric(20,4))
                when coalesce(b.order_id,'') = '' and LEFT(a.drawing_no,2) = 'JS' then cast(sum(a.qty * 4 * a.weight_1pcs * a.year_gold / 99.99) as numeric(20,4))
                when coalesce(b.order_id,'') = ''                                 then cast(sum(a.qty * a.weight_1pcs * a.year_gold / 99.99) as numeric(20,4))

                when coalesce(b.order_id,'') <> '' and LEFT(a.drawing_no,1) = 'S'  then cast(sum(b.qty * 4 * a.weight_1pcs * a.year_gold / 99.99) as numeric(20,4))
                when coalesce(b.order_id,'') <> '' and LEFT(a.drawing_no,2) = 'JS' then cast(sum(b.qty * 4 * a.weight_1pcs * a.year_gold / 99.99) as numeric(20,4))
                else cast(sum(b.qty * a.weight_1pcs * a.year_gold / 99.99) as numeric(20,4))
            end as total_weight_24k

        from base a
        left join {{ ref('khsx_stg_orderdetail') }} b
          on a.customer_order_id = b.customer_order_id
         and a.customer_order_line = b.customer_order_line
        group by 
            -- to_char(a.input_date, 'DD/MM/YYYY'),
            cast(a.input_date as date),
            a.drawing_no,
            b.order_id,
            a.type_name,
            b.bag_number
    )

    select
        date_out,
        sites,
        production_process,
        wc_name,
        std_process,
        type_name,
        department,
        production_line,
        bag_number, 
        sum(total_qty) as total_qty,
        sum(total_weight) as total_weight,
        sum(total_weight_24k) as total_weight_24k,
        0::numeric as std_time,
        0::numeric as stone_weight,
        sum(total_weight) as metal_weight
    from calc
    group by
        date_out
        , sites
        , production_process
        , wc_name, std_process
        , type_name
        , department
        , production_line
        , bag_number
),



-- ---------------------- INVOICE ----------------------
invoice as (

    with inv as (
        select
            -- to_char(a."InvoiceDate", 'DD/MM/YYYY') as date_out,
            cast(a."InvoiceDate" as date) as date_out,
            a."DrawingNo" as drawing_no,
            a."Sites" as sites,
            a."ProductionProcess" as production_process,
            'Invoice'::text as wc_name,
            54::int AS std_process,
            a."ItemTypeName" AS type_name,
            a."BagNumber" as bag_number,

            case
                when left(a."DrawingNo", 1) = 'S' then sum(a."Qty" * 4)
                when left(a."DrawingNo", 2) = 'JS' then sum(a."Qty" * 4)
                else sum(a."Qty")
            end as total_qty,

            case
                when left(a."DrawingNo",1) = 'S' then sum(a."Weight" * 4)
                else sum(a."Weight")
            end as total_weight,

            sum((a."MetalWeight" * a."YearGold") / 99.99) AS total_weight_24k,
            sum(a."StoneWeight") AS stone_weight,
            sum(a."MetalWeight") AS metal_weight

        from {{source("cdc","tblInvoice")}} a
        join {{ ref('khsx_stg_orderheader') }} b
          on a."Facility" = b.facility 
          and a."OrderNumber" = b.order_id
        join params p on TRUE
        where
            a."Origin" = 'SalesOrder'
            and b.order_type = 'P'
            and to_char(a."InvoiceDate", 'YYYYMMDD') between p.frm_date and p.to_date
            and a."YearGold" > 0
        group by
            -- to_char(a."InvoiceDate", 'DD/MM/YYYY'),
            cast(a."InvoiceDate" as date),
            a."DrawingNo",
            a."Sites",
            a."ProductionProcess",
            a."ItemTypeName",
            a."BagNumber"
    )

    select
        date_out,
        sites,
        production_process,
        wc_name,
        std_process,
        type_name,
        ''::text as department,
        ''::text as production_line,
        bag_number,
        SUM(total_qty) as total_qty,
        cast(sum(total_weight) as numeric(20,4)) as total_weight,
        cast(sum(total_weight_24k) as numeric(20,4)) as total_weight_24k,
        0::numeric as std_time,
        cast(sum(stone_weight) as numeric(20,4)) as stone_weight,
        cast(sum(metal_weight) as numeric(20,4)) as metal_weight
    from inv
    group by
        date_out
        , sites
        , production_process
        , wc_name
        , std_process
        , type_name
        , department
        , production_line
        , bag_number
)



---------------------- FINAL UNION ----------------------
select * from job_out

union all
select * from planning_in

union all
select * from wax_out

union all
select * from packing

union all
select * from follow_customer_order

union all
select * from invoice

