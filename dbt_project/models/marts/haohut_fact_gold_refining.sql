with s as (
    select * 
    from {{ ref('haohut_stg_eviction_gold') }}
), 
wt as (
    select * 
    from {{ ref('haohut_dim_worker_team') }}
), 
dd as (
    select * 
    from {{ ref('khsx_dim_date') }}
)


select
    {{ dbt_utils.generate_surrogate_key(["s.eviction_date_id", "s.eviction_line", "s.worker_team"]) }} as refining_key,
    d.date_key,
    wt.worker_team,
    s.sites,
    s.remark,
    sum(s.eviction_weight_24k) as refining_24k_weight
from s
left join wt on s.worker_team = wt.worker_team  
-- and s.worker_id = wt.worker_id 
-- and s.sites = wt.sites and s.worker_department = wt.worker_department
left join dd d on s.eviction_date_id = d.date_key
group by 1,2,3,4,5
