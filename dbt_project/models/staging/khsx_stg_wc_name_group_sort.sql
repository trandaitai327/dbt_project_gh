SELECT
    "Custom"        AS wc_name_group_adj,
    "Finishdate"    AS finish_gap_date,
    "WC_group_new"  AS wc_name_group_adj_number,
    "WC_name_group" AS order_wc_name_group
FROM {{ source('raw', 'wc_name_group_sort') }}