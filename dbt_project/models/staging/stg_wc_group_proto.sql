with temp as(
select wc_name, wc_group, seq 
from {{source('raw','wc_group_proto')}})
select * from temp