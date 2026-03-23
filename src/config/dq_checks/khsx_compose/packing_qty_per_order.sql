-- ============================================================
-- RECONCILIATION CHECK: packing_qty_per_order
-- Dashboard: khsx_compose
-- Purpose: So sánh tổng sản lượng packing theo PO giữa raw và mart
--
-- Source logic: SUM(Qty) từ cdc."BagHeader" nơi bag đã packed
-- Target logic: po_actual_qty từ khsx_fact_leadtime_order
-- ============================================================

WITH source AS (
    SELECT
        "OrderID" AS grain_key,
        SUM(CASE WHEN "Qty" > 0 THEN "Qty" ELSE 0 END) AS source_value
    FROM cdc."BagHeader"
    WHERE "OrderID" IS NOT NULL
    GROUP BY "OrderID"
),

target AS (
    SELECT
        order_id AS grain_key,
        po_actual_qty AS target_value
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
   OR ABS(delta) > 0
ORDER BY ABS(COALESCE(delta, 999999)) DESC
LIMIT 200
