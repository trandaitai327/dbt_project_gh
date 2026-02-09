with base as (
    select 
        bag_number,
        department as department_name,
        max(effic_line) as max_line
    from {{ref("khsx_stg_tblefficdetail")}}
    where wc_name = 'Wax tree'
    group by 1, 2
),

ranked as (
    select
        *,
        row_number() over (
            partition by bag_number
            order by max_line desc
        ) as rn
    from base
)

select
    bag_number,
    department_name
from ranked
where rn = 1
