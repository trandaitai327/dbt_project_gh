-- ============================================================
-- RECONCILIATION CHECK: bag_count_per_order
-- Dashboard: khsx_compose
-- Purpose: So sánh số lượng bag theo PO giữa raw data (cdc) và mart
--
-- Output contract: chỉ trả về rows có lệch (delta != 0 hoặc missing)
-- Columns: grain_key, source_value, target_value, delta, delta_pct
-- ============================================================

WITH source AS (
    SELECT
        "OrderID" AS grain_key,
        COUNT(DISTINCT "BagNumber") AS source_value
    FROM cdc."BagHeader"
    WHERE "OrderID" IS NOT NULL
    GROUP BY "OrderID"
),

target AS (
    SELECT
        order_id AS grain_key,
        po_bag_count AS target_value
    FROM dbo.khsx_fact_leadtime_order
),

comparison AS (
    SELECT
        COALESCE(s.grain_key, t.grain_key) AS grain_key,
        s.source_value,
        t.target_value,
        COALESCE(t.target_value, 0) - COALESCE(s.source_value, 0) AS delta,
        CASE
            WHEN s.source_value IS NOT NULL AND s.source_value > 0
            THEN ROUND(
                (COALESCE(t.target_value, 0) - s.source_value)::numeric
                / s.source_value * 100, 2
            )
        END AS delta_pct
    FROM source s
    FULL OUTER JOIN target t ON s.grain_key = t.grain_key
)

SELECT *
FROM comparison
WHERE delta IS NULL
   OR delta != 0
ORDER BY ABS(COALESCE(delta, 999999)) DESC
LIMIT 200
