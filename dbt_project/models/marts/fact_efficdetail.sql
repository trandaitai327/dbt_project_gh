with stg as (
    select 
        *
    from {{ref("stg_tblefficdetail")}} 
)

select * from stg