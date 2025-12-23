with stg as (
    select 
        *
    from {{ref("khsx_stg_lop")}} 
)

select * from stg