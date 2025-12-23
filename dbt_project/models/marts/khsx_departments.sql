select distinct 
	department_name,
	production_process_id
from {{ ref("khsx_dim_departments") }}
where production_process_id in ('SX-TSX', 'SX-XSX') and efficiency = 'TÍNH NĂNG SUẤT'