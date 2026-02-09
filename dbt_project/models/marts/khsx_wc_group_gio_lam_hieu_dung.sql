{{ config(
    materialized = 'table'
) }}

WITH wc_group_map AS (
    SELECT DISTINCT
        wc_group,
        UPPER(production_line) as production_line
    FROM {{ source("raw", "khsx_wc_group_to_production_line") }}
    WHERE production_line IS NOT NULL
),

productive_departments AS (
    SELECT
        department_key,
        department_name,
        UPPER(production_line_name) as production_line_name
    FROM {{ ref("dim_departments") }}
    WHERE efficiency = 'TÍNH NĂNG SUẤT'
),

fact_filtered AS (
    SELECT
        fp.department_key,
        fp.total_targettime
    FROM {{ ref("fact_productivity") }} fp
    WHERE fp.efficiency_date = current_date - interval '7 days'
    AND fp.is_leader = 0
),
base_agg as (
    SELECT
        w.wc_group,
        d.department_name,
        SUM(f.total_targettime) AS total_gio_lam_hieu_dung_cua_line
    FROM wc_group_map w
    JOIN productive_departments d
        ON w.production_line = d.production_line_name
    JOIN fact_filtered f
        ON d.department_key = f.department_key
    GROUP BY w.wc_group, d.department_name
),

tsx_wc_group_avg AS (
    SELECT
        wc_group,
        SUM(total_gio_lam_hieu_dung_cua_line)
            AS total_gio_lam_hieu_dung_cua_line_new
    FROM base_agg
    WHERE wc_group IN ('3. WAX', '3.1 WAX SET')
    GROUP BY wc_group
),

target_departments AS (
    SELECT DISTINCT
        department_name
    FROM base_agg
    WHERE wc_group NOT IN ('3. WAX', '3.1 WAX SET')
),

target_departments_rn AS (
    SELECT
        department_name,
        ROW_NUMBER() OVER (ORDER BY department_name) AS rn
    FROM target_departments
)


SELECT
    b.wc_group,
    b.department_name,
    b.total_gio_lam_hieu_dung_cua_line
FROM base_agg b
WHERE b.wc_group NOT IN ('3. WAX', '3.1 WAX SET')

UNION ALL

SELECT
    t.wc_group,
    d.department_name,
    t.total_gio_lam_hieu_dung_cua_line_new / ( MAX(d.rn) OVER () )  -- lấy tổng thời gian hiệu dụng của các tổ sáp ở xưởng TSX chia cho số lượng tổ có ở XSX
    AS total_gio_lam_hieu_dung_cua_line
FROM tsx_wc_group_avg t
CROSS JOIN target_departments_rn d

ORDER BY wc_group, department_name

