with fact as (
    select *
    from {{ ref('khsx_stg_mpdope') }}
)

select
    item_no,
    sum(std_time) as total_std_time
from fact
group by 1
