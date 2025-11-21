with source as (
    SELECT  "WCCode" as wc_code,"WCName" as wc_name
from{{source('raw','TblWorkCenter')}}
)
select * from source