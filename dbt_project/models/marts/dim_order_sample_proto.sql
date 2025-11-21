{{ config(materialized='table') }}
select *
from {{ref('khsx_dim_order')}}
where order_type in ('K','S')