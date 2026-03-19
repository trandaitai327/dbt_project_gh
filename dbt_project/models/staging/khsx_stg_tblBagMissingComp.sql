with source as (
    select 
        "BagNumber"         as bag_number,
        "WCCode"            as wc_code,
        "WCName"            as wc_name
    from {{ source("cdc", "tblBagMissingComp") }}
),

add_findings_flag as (
    select 
        *,
        (wc_name ilike '%Findings Missing%')::int as is_findings_missing,
        (wc_name ilike '%Findings return%')::int as is_findings_return,
        (wc_name ilike '%Stones%')::int as is_stones
    from source
),

sum_missing as (
    select 
        bag_number,
        sum(is_findings_missing) as count_findings_missing,
        sum(is_findings_return) as count_findings_return,
        sum(is_stones) as count_stones_missing
    from add_findings_flag
    group by bag_number
)

select * from sum_missing