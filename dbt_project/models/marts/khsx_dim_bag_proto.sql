select b.*
from {{ref("khsx_dim_bag")}} b
left  join {{ref('khsx_dim_order')}} o
	on b.order_id = o.order_id
where o.order_type in ('K', 'S')