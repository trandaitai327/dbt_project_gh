SELECT
    *
FROM {{ ref('khsx_stg_wc_name_group_sort') }}
WHERE wc_name_group_adj IS NOT NULL