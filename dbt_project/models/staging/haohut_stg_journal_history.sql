with journal_history as (
    select
        "Facility"             as facility,
        "JournalID"            as journal_id,
        "JournalLine"          as journal_line,
        "BagNumber"            as bag_number,
        "Sites"                as sites,
        "MetalType"            as metal_type,
        "DspStatus"            as dsp_status,
        "Qty"::numeric                  as qty,
        "StepName"             as step_name,
        "WCName"               as wc_name,
        "TotalWeightIn"::numeric        as total_weight_in,
        "TotalWeightOut"::numeric       as total_weight_out,
        "TotalRemovedWeight"::numeric   as total_removed_weight,
        "RealRemovedWeight"    as real_removed_weight,
        "YearGold"::numeric             as year_gold,
        "ProductionProcess"    as production_process,
        "RejectWeight"         as reject_weight,
        "DustWeight"           as dust_weight,
        (coalesce("RejectWeight"::numeric,0) * coalesce("YearGold"::numeric,0) / 99.99) as reject_weight_24k,
        (coalesce("DustWeight"::numeric,0) * coalesce("YearGold"::numeric,0) / 99.99) as dust_weight_24k,
        -- computed
        (coalesce("TotalWeightIn"::numeric,0) * coalesce("YearGold"::numeric,0) / 99.99) as weight_24k_in,
        (coalesce("TotalWeightOut"::numeric,0) * coalesce("YearGold"::numeric,0) / 99.99) as weight_24k_out,
        (coalesce("TotalRemovedWeight"::numeric,0) * coalesce("YearGold"::numeric,0) / 99.99) as weight_24k_loss,

        'JournalHistory'        as source
    from {{ source('cdc', 'JournalHistory') }}
    where "MetalType" = 'Gold' and "WCName" not in ('Stone checking')

    union all

    select
        "Facility"             as facility,
        "JournalID"            as journal_id,
        "JournalLine"          as journal_line,
        "BagNumber"            as bag_number,
        "Sites"                as sites,
        "MetalType"            as metal_type,
        "DspStatus"            as dsp_status,
        "Qty"::numeric                  as qty,
        "StepName"             as step_name,
        "WCName"               as wc_name,
        "TotalWeightIn"::numeric        as total_weight_in,
        "TotalWeightOut"::numeric       as total_weight_out,
        "TotalRemovedWeight"::numeric   as total_removed_weight,
        "RealRemovedWeight"    as real_removed_weight,
        "YearGold"::numeric             as year_gold,
        "ProductionProcess"    as production_process,
        "RejectWeight"         as reject_weight,
        "DustWeight"           as dust_weight,
        (coalesce("RejectWeight"::numeric,0) * coalesce("YearGold"::numeric,0) / 99.99) as reject_weight_24k,
        (coalesce("DustWeight"::numeric,0) * coalesce("YearGold"::numeric,0) / 99.99) as dust_weight_24k,
        -- computed
        (coalesce("TotalWeightIn"::numeric,0) * coalesce("YearGold"::numeric,0) / 99.99) as weight_24k_in,
        (coalesce("TotalWeightOut"::numeric,0) * coalesce("YearGold"::numeric,0) / 99.99) as weight_24k_out,
        (coalesce("TotalRemovedWeight"::numeric,0) * coalesce("YearGold"::numeric,0) / 99.99) as weight_24k_loss,

        'JournalHistory2026'        as source
    from {{ source('cdc', 'JournalHistory2026') }}
    where "MetalType" = 'Gold' and "WCName" not in ('Stone checking')

    union all

    select
        "Facility"             as facility,
        "JournalID"            as journal_id,
        "JournalLine"          as journal_line,
        "BagNumber"            as bag_number,
        "Sites"                as sites,
        "MetalType"            as metal_type,
        "DspStatus"            as dsp_status,
        "Qty"::numeric                  as qty,
        "StepName"             as step_name,
        "WCName"               as wc_name,
        "TotalWeightIn"::numeric        as total_weight_in,
        "TotalWeightOut"::numeric       as total_weight_out,
        "TotalRemovedWeight"::numeric   as total_removed_weight,
        "RealRemovedWeight"    as real_removed_weight,
        "YearGold"::numeric             as year_gold,
        "ProductionProcess"    as production_process,
        "RejectWeight"         as reject_weight,
        "DustWeight"           as dust_weight,
        (coalesce("RejectWeight"::numeric,0) * coalesce("YearGold"::numeric,0) / 99.99) as reject_weight_24k,
        (coalesce("DustWeight"::numeric,0) * coalesce("YearGold"::numeric,0) / 99.99) as dust_weight_24k,
        -- computed
        (coalesce("TotalWeightIn"::numeric,0) * coalesce("YearGold"::numeric,0) / 99.99) as weight_24k_in,
        (coalesce("TotalWeightOut"::numeric,0) * coalesce("YearGold"::numeric,0) / 99.99) as weight_24k_out,
        (coalesce("TotalRemovedWeight"::numeric,0) * coalesce("YearGold"::numeric,0) / 99.99) as weight_24k_loss,

        'JournalHistory2025'        as source
    from {{ source('raw', 'JournalHistory2025') }}
    where "MetalType" = 'Gold' and "WCName" not in ('Stone checking')
)

select *
from journal_history

