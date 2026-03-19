with fact as (
    select *
    from {{ ref('khsx_stg_mpdope') }}
)

select
    item_no,
    max(
        case
            when wc_name = 'Serve Casting' then 1
            else 0
        end
    ) as is_serve_casting,

    max(
        case
            when wc_name = 'Serve Findings' then 1
            else 0
        end
    ) as is_serve_findings,
    sum(std_time) as total_std_time
from fact
group by 1
