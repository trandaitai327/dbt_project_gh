--{{ config(materialized='table')}}
with get_customer as(
    select distinct customer_code 
from {{ ref('khsx_stg_followcustomerorder') }}

)
,
temp as (
    Select 
    l.customer_code,
    r.customer_name,
    r.customer_type,
    r.province_code,
    r.contract_date,
    r.last_modified_date
FROM get_customer l
left join {{ ref('khsx_stg_tblcustomer') }} r
on l.customer_code= r.customer_code
where l.customer_code is not null and l.customer_code != ''
)
SELECT
    {{ dbt_utils.generate_surrogate_key(['customer_code'])}} AS customer_key,
    *
FROM temp
