{{ config(
    materialized = 'table',
    unique_key = ['item_no', 'ope_seq'],

    indexes = [
        {'columns': ['item_no'],  'type': 'btree'},
        {'columns': ['item_no', 'wc_name'],  'type': 'btree'}
    ]
)

}}

-- {% if is_incremental() %}
-- with max_ts as (
--     select max(last_modified_date) as last_ts
--     from {{ this }}
-- ),
-- {% endif %}

-- latest_seq AS (
--     SELECT DISTINCT ON (item_no, ope_seq)
--            *
--     FROM {{ ref('khsx_stg_mpdope') }}
--     {% if is_incremental() %}
--         WHERE last_modified_date > coalesce((select last_ts from max_ts), '1990-01-01')  -- full load khi bảng rỗng
--     {% endif %}
--     ORDER BY item_no, ope_seq, last_modified_date DESC

-- ),
-- dedup_wc AS (
--     SELECT DISTINCT ON (item_no, wc_name)
--            *
--     FROM latest_seq
--     ORDER BY item_no, wc_name, last_modified_date DESC
-- )

-- src as (
--     select *,
--         row_number() over (
--             partition by item_no, wc_name
--             order by ope_seq    -- lần đầu xuất hiện
--         ) as rn
--     from {{ ref('khsx_stg_mpdope') }}
-- ),

-- dedup as (
--     select *
--     from src
--     where rn = 1 -- giữ bản đầu tiên
--     {% if is_incremental() %}
--       AND last_modified_date > coalesce((select last_ts from max_ts), '1990-01-01')  -- full load khi bảng rỗng
--     {% endif %}

-- )
with src as (
    select
        *,
        sum(std_time) over (partition by item_no, wc_name) as total_stdtime,
        row_number() over (partition by item_no, wc_name order by ope_seq desc) as rn
    from {{ ref('khsx_stg_mpdope') }}
)

select
    item_no,
    ope_seq,
    wc_code,
    wc_name,
    total_stdtime as std_time,
    -- Tổng thời gian từ công đoạn hiện tại đến các công đoạn sau
    sum(total_stdtime) over (
        partition by item_no
        order by ope_seq
        rows between current row and unbounded following
    ) as remain_std_time,

    -- Tổng thời gian từ công đoạn hiện tại đến các công đoạn trước
    sum(total_stdtime) over (
        partition by item_no
        order by ope_seq
        rows between unbounded preceding and current row
    ) as pass_std_time,
    last_modified_date

from  src
where rn = 1
order by item_no, ope_seq

