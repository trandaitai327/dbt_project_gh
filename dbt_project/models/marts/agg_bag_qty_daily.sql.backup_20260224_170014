WITH 
base AS (
    SELECT 
        fb.bag_number,
        COALESCE(fb.date_in, fb.date_out) AS date_in_adj,
        COALESCE(fb.date_out, fb.date_in) AS date_out_adj
    FROM {{ ref('fact_bag_process') }}  fb--postgres.core.fact_baghistory fb
	WHERE fb.wc_name NOT IN ('Packing', 'Cancel') AND COALESCE(fb.date_in, fb.date_out) >= '2024-01-01' --and bag_number = '4410984A'
),
bag_qty AS (
    SELECT 
        db.bag_number,
        db.qty_adj
    FROM {{ ref('dim_bag') }} db --postgres.core.dim_bag db
    WHERE db.order_type = 'P' --and bag_number = '4410984A'
),
expanded AS (
    SELECT 
        b.bag_number,
        gs::date AS active_date,
        COALESCE(q.qty_adj, 0) AS qty_adj
    FROM base b
    LEFT JOIN bag_qty q ON b.bag_number = q.bag_number
    CROSS JOIN LATERAL generate_series(
        b.date_in_adj::date, 
        b.date_out_adj::date, 
        '1 day'::interval
    ) AS gs -- trong mỗi bag, expand date list từ date_in_adj đến date_out_adj
),
expanded_for_slicers AS (
	SELECT DISTINCT
		e.bag_number,
		e.active_date,
		COALESCE(bq.qty_adj, 0) AS qty_adj
	FROM expanded e
	LEFT JOIN bag_qty bq ON e.bag_number = bq.bag_number
	),
count_per_bag AS (
    SELECT 
        bag_number,
        COUNT(DISTINCT active_date) AS cnt_days
    FROM expanded
    GROUP BY bag_number
),
qty_per_day AS (
    SELECT 
        e.active_date,
        SUM(e.qty_adj) AS qty_adj_per_day
    FROM expanded e
    GROUP BY e.active_date
),
qty_for_slicer AS (
    SELECT 
        es.active_date,
        SUM(es.qty_adj / NULLIF(c.cnt_days, 0)) AS M_qty_adj_for_slicer
    FROM expanded_for_slicers es
    JOIN count_per_bag c ON es.bag_number = c.bag_number
    GROUP BY es.active_date
)
SELECT 
    q.active_date,
    q.qty_adj_per_day,
    s.M_qty_adj_for_slicer
FROM qty_per_day q
LEFT JOIN qty_for_slicer s ON q.active_date = s.active_date
ORDER BY q.active_date
