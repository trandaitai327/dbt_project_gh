-- ============================================================
-- MODEL: 
-- PURPOSE: Chuẩn hóa tên cột và append các file csv hang_khach_tra_ve
-- ============================================================

{{ config(
    materialized = 'view'
) }}

-- ============================================================
-- DEFINE SOURCE 
-- ============================================================

-- {% set src_2025 = ref('hang_khach_tra_ve_nam_2025') %}
-- {% set src_2026 = ref('hang_khach_tra_ve_nam_2026') %}


-- ========================
-- NORMALIZE COLUMNS
-- ========================

-- {% set cols_2025 = normalize_columns(src_2025) %}
-- {% set cols_2026 = normalize_columns(src_2026) %}


-- ========================
-- TRANSFORM 2025
-- ========================

{% set cols = normalize_columns(ref('hang_khach_tra_ve_nam_2026')) %}

select
    {{ cols | join(', ') }}
from {{ ref('hang_khach_tra_ve_nam_2026') }}
limit 10

-- with 

-- data_2025 as (
--     select
--         {{ cols_2025 | join(', ') }}
--     from {{ src_2025 }}
-- )

-- select * from data_2025



-- ========================
-- FINAL UNION
-- ========================
-- select * from data_2025
-- union all
-- select * from data_2026