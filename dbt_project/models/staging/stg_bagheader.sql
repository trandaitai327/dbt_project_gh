{{ config(materialized='table')}}

with bagheader as (

    -- BagHeader chính
    select
        "Facility"               as facility,
        upper("BagNumber")       as bag_number,
        "ItemNo"                 as item_no,
        "DrawingNo"              as drawing_no,
        "Qty"                    as qty,
        "StepCode"               as step_code,
        "WCCode"                 as wc_code,
        "Type"                   as type,
        "OrderNumber"            as order_number,
        "CustomerCode"           as customer_code,
        "Status"                 as status,
        "Weight"                 as weight,
        "LOP"                    as lop,
        "CurrentID"              as current_id,
        "CurrentWorkerID"        as current_worker_id,
        "CurrentWorkerName"      as current_worker_name,
        "StepName"               as step_name,
        "WCName"                 as wc_name,
        "JournalID"              as journal_id,
        "StoneWeightWS"          as stone_weight_ws,
        "StoneWeight"            as stone_weight,
        "NotMetalWeight"         as not_metal_weight,
        "LastJobDate"            as last_job_date,
        "FinishDate"             as finish_date,
        "Remark"                 as remark,
        "Origin"                 as origin,
        "CastingWeight"          as casting_weight,
        "FindingWeight"          as finding_weight,
        "RemarkServeCasting"     as remark_serve_casting,
        "YearGold"               as year_gold,
        "WorkerTeam"             as worker_team,
        "Sites"                  as sites,
        "ProductionProcess"      as production_process,
        "DeliveryOrder"          as delivery_order,
        "Flask"                  as flask,
        "StartDate"              as start_date,
        "PreCastingDate"         as pre_casting_date,
        "Line"                   as line,
        "LineWax"                as line_wax,
        "SO"                     as so,
        'BagHeader' as source,
        'WIP' as is_in_bagheader
    from {{ source('cdc','BagHeader') }}
    where "Origin" = 'SalesOrder' and "CustomerCode" not in ('SAMPLE', 'NEW SAMPLE', 'SIP', 'TEST')

    union all 

    -- BagHeader 2026
    select
        "Facility",
        upper("BagNumber"),
        "ItemNo",
        "DrawingNo",
        "Qty",
        "StepCode",
        "WCCode",
        "Type",
        "OrderNumber",
        "CustomerCode",
        "Status",
        "Weight",
        "LOP",
        "CurrentID",
        "CurrentWorkerID",
        "CurrentWorkerName",
        "StepName",
        "WCName",
        "JournalID",
        "StoneWeightWS",
        "StoneWeight",
        "NotMetalWeight",
        "LastJobDate",
        "FinishDate",
        "Remark",
        "Origin",
        "CastingWeight",
        "FindingWeight",
        "RemarkServeCasting",
        "YearGold",
        "WorkerTeam",
        "Sites",
        "ProductionProcess",
        "DeliveryOrder",
        "Flask",
        "StartDate",
        "PreCastingDate",
        "Line",
        "LineWax",
        "SO",
        'BagHeader2026' as source,
        'Done' as is_in_bagheader
    from {{ source('cdc','Bagheader2026') }}
    where "Origin" = 'SalesOrder' and "CustomerCode" not in ('SAMPLE', 'NEW SAMPLE', 'SIP', 'TEST')


    union all 

    -- BagHeader 2025
    select
        "Facility",
        upper("BagNumber"),
        "ItemNo",
        "DrawingNo",
        "Qty",
        "StepCode",
        "WCCode",
        "Type",
        "OrderNumber",
        "CustomerCode",
        "Status",
        "Weight",
        "LOP",
        "CurrentID",
        "CurrentWorkerID",
        "CurrentWorkerName",
        "StepName",
        "WCName",
        "JournalID",
        "StoneWeightWS",
        "StoneWeight",
        "NotMetalWeight",
        "LastJobDate",
        "FinishDate",
        "Remark",
        "Origin",
        "CastingWeight",
        "FindingWeight",
        "RemarkServeCasting",
        "YearGold",
        "WorkerTeam",
        "Sites",
        "ProductionProcess",
        "DeliveryOrder",
        "Flask",
        "StartDate",
        "PreCastingDate",
        "Line",
        "LineWax",
        "SO",
        'BagHeader2025' as source,
        'Done' as is_in_bagheader
    from {{ source('raw','Bagheader2025') }}
    where "Origin" = 'SalesOrder' and "CustomerCode" not in ('SAMPLE', 'NEW SAMPLE', 'SIP', 'TEST')

    union all 

    -- BagHeader 2024
    select
        "Facility",
        upper("BagNumber"),
        "ItemNo",
        "DrawingNo",
        "Qty",
        "StepCode",
        "WCCode",
        "Type",
        "OrderNumber",
        "CustomerCode",
        "Status",
        "Weight",
        "LOP",
        "CurrentID",
        "CurrentWorkerID",
        "CurrentWorkerName",
        "StepName",
        "WCName",
        "JournalID",
        "StoneWeightWS",
        "StoneWeight",
        "NotMetalWeight",
        "LastJobDate",
        "FinishDate",
        "Remark",
        "Origin",
        "CastingWeight",
        "FindingWeight",
        "RemarkServeCasting",
        "YearGold",
        "WorkerTeam",
        "Sites",
        "ProductionProcess",
        "DeliveryOrder",
        "Flask",
        "StartDate",
        "PreCastingDate",
        "Line",
        'LineWax' as "LineWax",
        "SO",
        'BagHeader2024' as source,
        'Done' as is_in_bagheader
    from {{ source('raw','Bagheader2024') }}
    where "Origin" = 'SalesOrder' and "CustomerCode" not in ('SAMPLE', 'NEW SAMPLE', 'SIP', 'TEST')
),

bagheader_rn as (
	select 
		row_number() over (
			partition by bag_number
			order by last_job_date desc
		) as rn,
		*
	from bagheader
)


select
    bh.*,
    --'OrderType' as order_type
    oh."OrderType" as order_type
from bagheader_rn bh
left join {{ source('cdc','OrderHeader') }} oh
    on bh.order_number = oh."OrderID"
where bh.rn = 1



