with source as (
    select 
    *
    from {{source("raw", "tblEfficDetail")}}
),


renamed as (
    select 
        UPPER("BagNumber")   as bag_number,
        "Line"               as effic_line,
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
        "ProductionProcessID"   as production_process_id
    from source
    where production_process_id in ('SX-TSX', 'SX-XSX')
)

select * 
from renamed