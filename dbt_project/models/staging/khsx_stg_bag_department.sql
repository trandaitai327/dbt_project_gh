with base as (
    select 
        bag_number,
        department as department_name,
        count(*) as cnt,
        max(effic_line) as max_line
    from {{ref("khsx_stg_tblefficdetail")}}
    where wc_name = 'Polishing'
    group by 1, 2
),

ranked as (
    select
        *,
        row_number() over (
            partition by bag_number
            order by cnt, max_line desc
        ) as rn
    from base
)

select
    bag_number,
    department_name
from ranked
where rn = 1
