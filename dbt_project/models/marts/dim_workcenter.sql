select wc_code,wc_name

from {{ ref('stg_workcenter') }}


