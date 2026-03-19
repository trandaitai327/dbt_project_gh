-- Auto-create indexes after Airbyte extract
CREATE INDEX IF NOT EXISTS idx_fact_bag_dates_wc 
ON core.fact_bag_process(date_in, date_out, wc_name) 
WHERE wc_name NOT IN ('Packing', 'Cancel');

CREATE INDEX IF NOT EXISTS idx_fact_bag_bag_number 
ON core.fact_bag_process(bag_number);

CREATE INDEX IF NOT EXISTS idx_dim_bag_number_type 
ON core.dim_bag(bag_number, order_type) 
WHERE order_type = 'P';

ANALYZE core.fact_bag_process;
ANALYZE core.dim_bag;
