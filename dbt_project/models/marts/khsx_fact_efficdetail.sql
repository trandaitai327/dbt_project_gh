with stg as (
    select 
        *
    from {{ref("khsx_stg_tblefficdetail")}} 
)

select * from stg