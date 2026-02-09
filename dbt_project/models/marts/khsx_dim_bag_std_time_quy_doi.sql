{{ config(
    materialized = 'table',
    unique_key = ['bag_number', 'wc_name'],
    indexes = [
        {'columns': ['bag_number'], 'type': 'btree'},
        {'columns': ['bag_number', 'wc_name'], 'type': 'btree'},
        {'columns': ['item_no'], 'type': 'btree'}
    ]
) }}

-- ============================================================
-- MODEL: khsx_dim_bag_std_time_quy_doi
-- PURPOSE: Tính std_time đã quy đổi cho từng bag và wc
--          Giúp khsx_dim_bag không tăng số dòng khi join
-- ============================================================

WITH
-- Lấy thông tin cần thiết từ stg_bagheader để tính hệ số nhân
-- Sử dụng stg_bagheader thay vì khsx_dim_bag để tránh circular dependency
bag_info AS (
    SELECT DISTINCT
        bag_number,
        item_no,
        customer_code,
        lop,
        year_gold,
        qty,
        last_job_date
    FROM {{ ref('stg_bagheader') }}
    WHERE item_no IS NOT NULL
        AND bag_number IS NOT NULL
),

-- Join với TẤT CẢ các wc trong khsx_dim_mpdope
-- Tính hệ số nhân (base multiplier) cho từng wc dựa trên logic từ get_stdTimeByOrder function
all_wc_std_time AS (
    SELECT 
        b.bag_number,
        b.item_no,
        b.customer_code,
        b.lop,
        b.year_gold,
        b.qty,
        b.last_job_date,
        m.wc_code,
        m.wc_name,
        m.ope_seq,
        m.std_time,
        -- Tính hệ số nhân theo logic: ưu tiên KH 'H PHUC', sau đó các trường hợp khác
        CASE
            -- Ưu tiên 1: Khách hàng 'H PHUC'
            WHEN UPPER(TRIM(b.customer_code)) = 'H PHUC' THEN
                CASE
                    WHEN m.wc_code = '7017' AND b.lop IN ('61W','75W') THEN 0.7
                    WHEN m.wc_code = '7008' AND b.lop IN ('61W','75W') THEN 0.5
                    WHEN m.wc_code = '7017' AND b.lop = '61Y' THEN 0.2
                    WHEN m.wc_code = '7008' AND b.lop = '61Y' THEN 0.2
                    ELSE 0
                END
            -- Ưu tiên 2: Các khách hàng khác
            WHEN m.wc_code = '7017' AND b.lop = '75W' THEN 0.7
            WHEN m.wc_code = '7008' AND b.lop = '75W' THEN 0.5
            WHEN m.wc_code = '7017' AND b.lop IN ('41.6W','41.7W','58.5W','61W') THEN 0.4
            WHEN m.wc_code IN ('7008','7017') AND b.lop IN ('75R','75Y') THEN 0.4
            WHEN m.wc_code = '7003' AND b.year_gold > 64 THEN 1.0
            ELSE 0
        END AS base_multiplier
    FROM bag_info b
    LEFT JOIN {{ ref("khsx_dim_mpdope") }} m
    ON b.item_no = m.item_no
),

-- Tính std_time đã quy đổi cho từng wc
wc_std_time_quy_doi AS (
    SELECT 
        *,
        std_time * (1 + COALESCE(base_multiplier, 0)) AS std_time_quy_doi
    FROM all_wc_std_time
),

-- Tính remain_std_time và pass_std_time từ các wc đã quy đổi
-- remain = tổng std_time_quy_doi từ wc hiện tại đến cuối (theo ope_seq)
-- pass = tổng std_time_quy_doi từ đầu đến wc hiện tại
-- Note: Partition theo bag_number, item_no để tránh tính tổng cho tất cả các bag có cùng item_no
wc_std_time_with_remain_pass AS (
    SELECT 
        bag_number,
        qty,
        item_no,
        wc_name,
        wc_code,
        last_job_date,
        ope_seq,
        std_time,
        std_time_quy_doi,
        base_multiplier,
        -- remain_std_time_quy_doi: tổng từ wc hiện tại đến cuối (theo ope_seq)
        sum(std_time_quy_doi) OVER (
            PARTITION BY bag_number, item_no
            ORDER BY ope_seq
            ROWS BETWEEN CURRENT ROW AND UNBOUNDED FOLLOWING
        ) AS remain_std_time_quy_doi,
        -- pass_std_time_quy_doi: tổng từ đầu đến wc hiện tại
        sum(std_time_quy_doi) OVER (
            PARTITION BY bag_number, item_no
            ORDER BY ope_seq
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ) AS pass_std_time_quy_doi
    FROM wc_std_time_quy_doi
),

-- Tổng hợp bag_std_time_total cho mỗi bag_number
bag_std_time_total AS (
    SELECT 
        bag_number,
        item_no,
        sum(std_time_quy_doi) AS bag_std_time_total
    FROM wc_std_time_quy_doi
    GROUP BY bag_number, item_no
)

-- Kết quả cuối cùng: mỗi bag_number có nhiều wc_name với std_time đã quy đổi
SELECT 
    w.bag_number,
    w.item_no,
    w.wc_name,
    w.wc_code,
    w.last_job_date,
    w.ope_seq,
    w.std_time,
    w.std_time_quy_doi,
    w.std_time_quy_doi * w.qty AS std_time_quy_doi_qty_actual,
    w.remain_std_time_quy_doi,
    w.pass_std_time_quy_doi,
    b.bag_std_time_total
FROM wc_std_time_with_remain_pass w
LEFT JOIN bag_std_time_total b
ON w.bag_number = b.bag_number AND w.item_no = b.item_no
