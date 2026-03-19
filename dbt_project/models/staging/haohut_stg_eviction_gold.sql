select
    "InputDate"::date         as input_date,
    "EvictionDate"      as eviction_date,
    concat("EvictionDate", '01')::int     as eviction_date_id,
    "Sites"             as sites,
    "WorkerTeam"         as worker_team,
    "Line"              as eviction_line,
    "Weight"::numeric            as weight,
    "YearGold"::numeric          as year_gold,
    "Remark"            as remark,
    (coalesce("Weight"::numeric,0) * coalesce("YearGold"::numeric,0) / 99.99) as eviction_weight_24k
from {{ source('cdc', 'tblEvictionGold') }}
