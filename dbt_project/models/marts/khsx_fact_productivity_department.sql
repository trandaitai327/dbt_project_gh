with fact as (
    select *
    from {{ ref('fact_productivity') }}
)

select
    efficiency_date,
    department_name,
    sum(total_giolam) as total_gio_lam_cua_to
from fact
group by 1,2
