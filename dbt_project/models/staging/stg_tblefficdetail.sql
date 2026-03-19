with source as (
    select 
    *
    from {{source("cdc", "tblEfficDetail")}}
),


renamed as (
    select 
        UPPER("BagNumber")   as bag_number,
        "Line"               as effic_line,
        "WCCode"             as wc_code,
        "WCName"             as wc_name,
        "WorkerID"           as worker_id,
        "DateInput"          as date_input,
        "WorkerInput"        as worker_input,
        "EfficiencyDate"     as efficiency_date,
        "StdTime"            as std_time,
        "StoneQty"           as stone_qty,
        "StoneFailQty"       as stone_fail_qty,
        "StoneMoveQty"       as stone_move_qty,
        "Department"         as department,
        "ProductionLine"     as production_line,
        "WorkerName"         as worker_name,
        "ProductionProcessID"   as production_process_id,
        "QtyDisWorker" as qty_dis_worker,
        "ReturnDate" as return_date,
        "StatusEffic" as status_effic
    from source
    -- where "ProductionProcessID" in ('SX-TSX', 'SX-XSX','SX - QLCL')
)


select * 
from renamed