{{ config(
    materialized = 'incremental',
    unique_key = ['bag_number', 'bag_line'],
    indexes=[
        {'columns': ['bag_number'], 'type': 'btree'},
        {'columns': ['wc_name_adj', 'bag_number', 'date_in'], 'type': 'btree'},
        {'columns': ['date_in'], 'type': 'btree'}
    ]
) }}


with baghistory as (

    -- BagHistory chính
    select
        bh."Facility"               as facility,
        upper(bh."BagNumber")       as bag_number,
        bh."BagLine"                as bag_line,
        bh."WCCode"                 as wc_code,
        bh."WCName"                 as wc_name,
        bh."Type"                   as type,
        bh."CurrentID"              as current_id,
        bh."WorkerIN"               as worker_in,
        bh."WorkerOut"              as worker_out,
        bh."ForWorker"              as for_worker,
        bh."Qty"                    as qty,
        bh."DateIn"                 as date_in,
        bh."DateOut"                as date_out,
        bh."WeightIN"               as weight_in,
        bh."WeightOUT"              as weight_out,
        bh."StoneQty"               as stone_qty,
        bh."StoneWeight"            as stone_weight,
        bh."RejectQty"              as reject_qty,
        bh."RejectWeight"           as reject_weight,
        bh."DustWeight"             as dust_weight,
        bh."DspStatus"              as dsp_status,
        bh."StoneWeightWS"          as stone_weight_ws,
        bh."StoneReject"            as stone_reject,
        bh."Sites"                  as sites,
        bh."ProductionProcess"      as production_process,
        bh."RepairQty"              as repair_qty,
        bh."RepairRemark"           as repair_remark,
        bhh."OrderNumber"           as order_number,
        bhh."Origin"                as origin,
        'BagHistory'                as source
        --bhh."ty"
    from {{ source('cdc','BagHistory') }} bh
    inner join {{ source('cdc','BagHeader') }} bhh
        on upper(bh."BagNumber") = upper(bhh."BagNumber")
    where bhh."Origin" = 'SalesOrder' or bhh."Origin" is null

    union all
    -- BagHistory backup 2026
    select
        bh."Facility",
        upper(bh."BagNumber"),
        bh."BagLine",
        bh."WCCode",
        bh."WCName",
        bh."Type",
        bh."CurrentID",
        bh."WorkerIN",
        bh."WorkerOut",
        bh."ForWorker",
        bh."Qty",
        bh."DateIn",
        bh."DateOut",
        bh."WeightIN",
        bh."WeightOUT",
        bh."StoneQty",
        bh."StoneWeight",
        bh."RejectQty",
        bh."RejectWeight",
        bh."DustWeight",
        bh."DspStatus",
        bh."StoneWeightWS",
        bh."StoneReject",
        bh."Sites",
        bh."ProductionProcess",
        bh."RepairQty",
        bh."RepairRemark",
        bhh."OrderNumber",
        bhh."Origin",
        'BagHistory2026'                as source
    from {{ source('cdc','Baghistory2026') }} bh
    inner join {{ source('cdc','Bagheader2026') }} bhh
        on upper(bh."BagNumber") = upper(bhh."BagNumber")
    where bhh."Origin" = 'SalesOrder' and DATE_PART('year', "DateIn") = 2026


    union all
    -- BagHistory backup 2025
    select
        bh."Facility",
        upper(bh."BagNumber"),
        bh."BagLine",
        bh."WCCode",
        bh."WCName",
        bh."Type",
        bh."CurrentID",
        bh."WorkerIN",
        bh."WorkerOut",
        bh."ForWorker",
        bh."Qty",
        bh."DateIn",
        bh."DateOut",
        bh."WeightIN",
        bh."WeightOUT",
        bh."StoneQty",
        bh."StoneWeight",
        bh."RejectQty",
        bh."RejectWeight",
        bh."DustWeight",
        bh."DspStatus",
        bh."StoneWeightWS",
        bh."StoneReject",
        bh."Sites",
        bh."ProductionProcess",
        bh."RepairQty",
        bh."RepairRemark",
        bhh."OrderNumber",
        bhh."Origin",
        'BagHistory2025'                as source
    from {{ source('raw','Baghistory2025') }} bh
    inner join {{ source('raw','Bagheader2025') }} bhh
        on upper(bh."BagNumber") = upper(bhh."BagNumber")
    where bhh."Origin" = 'SalesOrder' and DATE_PART('year', "DateIn") = 2025



    union all

    -- BagHistory backup 2024
    select
        bh."Facility",
        upper(bh."BagNumber"),
        bh."BagLine",
        bh."WCCode",
        bh."WCName",
        bh."Type",
        bh."CurrentID",
        bh."WorkerIN",
        bh."WorkerOut",
        bh."ForWorker",
        bh."Qty",
        bh."DateIn",
        bh."DateOut",
        bh."WeightIN",
        bh."WeightOUT",
        bh."StoneQty",
        bh."StoneWeight",
        bh."RejectQty",
        bh."RejectWeight",
        bh."DustWeight",
        bh."DspStatus",
        bh."StoneWeightWS",
        bh."StoneReject",
        bh."Sites",
        bh."ProductionProcess",
        bh."RepairQty",
        bh."RepairRemark",
        bhh."OrderNumber",
        bhh."Origin",
        'BagHistory2024'                as source
    from {{ source('raw','Baghistory2024') }} bh
    inner join {{ source('raw','Bagheader2024') }} bhh
        on upper(bh."BagNumber") = upper(bhh."BagNumber")
    where bhh."Origin" = 'SalesOrder'  and DATE_PART('year', "DateIn") = 2024 -- có các trường hợp oulier trong source, vd: BagNumber '4264493A', '4244547A', '4244213A'
  
)

select 
    bag_number,
    bag_line,
    wc_code,
    worker_in,
    worker_out,
    for_worker,
    date_in,
    date_out,
    source,
    -- wc_name_adj
    CASE
        WHEN wc_name LIKE '%Waiting Serve Metal%' THEN 'Waiting Serve Metal'
        WHEN wc_name LIKE '%Waiting Casting tree%' THEN 'Waiting Casting tree'
        WHEN wc_name LIKE '%Wax setting%' THEN 'Wax setting'   
        WHEN wc_name LIKE '%Wax%' THEN 'Wax'--- Wax from9959
        ELSE wc_name
    END AS wc_name_adj,

    COUNT(*) OVER (
        PARTITION BY bag_number, wc_name -- không dùng wc_code vì có các wc_name khác nhau có cùng một wc_code 
    ) AS cnt_bag_wc,

    ROW_NUMBER() OVER (
        PARTITION BY bag_number, wc_name
        ORDER BY date_in
    ) AS visit_order


from baghistory
{% if is_incremental() %}
    -- Lấy date_in lớn nhất trong bảng hiện tại
    -- Trừ đi 3 ngày để tránh late-arriving data
    WHERE date_in >= (
        SELECT COALESCE(MAX(date_in), '1900-01-01'::DATE) - INTERVAL '3 days'
        FROM {{ this }}
    )
{% endif %}