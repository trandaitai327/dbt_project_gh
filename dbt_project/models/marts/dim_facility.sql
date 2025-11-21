with base as (
    select distinct facility_id, site_id
    from {{ ref('stg_employee') }}
)
select
    row_number() over (order by facility_id) as facility_key,
    facility_id,
    site_id
from base
