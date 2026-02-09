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
        bhh."Origin"                as origin
        --bhh."ty"
    from {{ source('raw','BagHistory') }} bh
    inner join {{ source('raw','BagHeader') }} bhh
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
        bhh."Origin"
    from {{ source('raw','Baghistory2026') }} bh
    inner join {{ source('raw','Bagheader2026') }} bhh
        on upper(bh."BagNumber") = upper(bhh."BagNumber")
    where bhh."Origin" = 'SalesOrder'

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
        bhh."Origin"
    from {{ source('raw','Baghistory2025') }} bh
    inner join {{ source('raw','Bagheader2025') }} bhh
        on upper(bh."BagNumber") = upper(bhh."BagNumber")
    where bhh."Origin" = 'SalesOrder'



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
        bhh."Origin"
    from {{ source('raw','Baghistory2024') }} bh
    inner join {{ source('raw','Bagheader2024') }} bhh
        on upper(bh."BagNumber") = upper(bhh."BagNumber")
    where bhh."Origin" = 'SalesOrder'
  
)

select * from baghistory
