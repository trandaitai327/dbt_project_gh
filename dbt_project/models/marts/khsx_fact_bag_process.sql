{{ config(
    materialized = 'incremental',
    unique_key = ['bag_number', 'bag_line'],

    indexes=[
        {'columns': ['bag_number'], 'type': 'btree'},
        {'columns': ['wc_name_adj', 'bag_number', 'date_in'], 'type': 'btree'},
        {'columns': ['date_in'], 'type': 'btree'}
    ]
) }}


WITH
src_bag_history as (
    SELECT
        CONCAT(bag_number, '_', bag_line) as bag_history_key,
        *,
        EXTRACT(DAY FROM (date_out - date_in)) as duration_in_out,

        CAST(TO_CHAR(date_in, 'YYYYMMDD') AS INT) AS date_in_key,
        CAST(TO_CHAR(date_out, 'YYYYMMDD') AS INT) AS date_out_key

    FROM {{ ref('khsx_stg_baghistory') }}
    {% if is_incremental() %}
    WHERE date_in >= (
        SELECT COALESCE(MAX(date_in), '1900-01-01'::DATE) - INTERVAL '3 days'
        FROM {{ this }}
    )
    {% endif %}
),

joined_department AS (
    SELECT
        l.*,
        r.department_key

    FROM src_bag_history l
    LEFT JOIN {{ ref('khsx_dim_employee') }} r
        ON l.for_worker = r.employee_id
)
,

final as (
    select 
        *,
        {{ dbt_utils.generate_surrogate_key(['bag_number'])}} AS bag_key,
        {{ dbt_utils.generate_surrogate_key(['worker_in']) }} AS worker_in_key,
        {{ dbt_utils.generate_surrogate_key(['worker_out']) }} AS worker_out_key,
        {{ dbt_utils.generate_surrogate_key(['for_worker']) }} AS for_worker_key,

        {{ dbt_utils.generate_surrogate_key(['wc_code']) }} AS wc_key
    from joined_department
)

SELECT * FROM final

