with source as (
    select 
        "BagNumber"         as bag_number,
        "WCCode"            as wc_code,
        "WCName"            as wc_name
    from {{ source("raw", "tblBagMissingComp") }}
),

add_findings_flag as (
    select 
        *,
        (wc_name ilike '%Findings%')::int as is_findings,
        (wc_name ilike '%Stones%')::int AS is_stones
    from source
)

select * from add_findings_flag