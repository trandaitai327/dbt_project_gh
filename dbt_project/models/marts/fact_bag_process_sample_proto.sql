{{ config(materialized='table') }}

select 
	b.order_id,o.order_type,bp.*, gp.wc_group
	from   {{ref('khsx_fact_bag_process')}} bp
	join  {{ref('khsx_dim_bag')}} b on bp.bag_number = b.bag_number
	left  join {{ref('khsx_dim_order')}} o
	on b.order_id = o.order_id
	
    left join {{ref('stg_wc_group_proto')}} gp 
    on bp.wc_name_adj =gp.wc_name
    where o.order_type in ('K', 'S')