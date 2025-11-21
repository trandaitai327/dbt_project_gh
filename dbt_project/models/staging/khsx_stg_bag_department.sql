with base as (
    select 
        bag_number,
        department as department_name,
        count(*) as cnt
    from {{ref("khsx_stg_tblefficdetail")}}
    group by 1, 2
),

ranked as (
    select
        *,
        row_number() over (
            partition by bag_number
            order by cnt desc, department_name
        ) as rn
    from base
)

select
    bag_number,
    department_name
from ranked
where rn = 1
