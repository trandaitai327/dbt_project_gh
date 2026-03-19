-- TEST 1: Power BI hiện tại (BAD - Full scan)
-- Giống như Power BI đang làm
SELECT COUNT(*) as rows, pg_size_pretty(SUM(pg_column_size(khsx_fact_bag_process.*))) as data_size
FROM test.khsx_fact_bag_process;

-- Time: ~30 seconds
-- Result: 11.6 million rows, ~11GB

---

-- TEST 2: With date filter (GOOD - Fast)
-- Như Power BI NÊN làm
SELECT COUNT(*) as rows, pg_size_pretty(SUM(pg_column_size(khsx_fact_bag_process.*))) as data_size
FROM test.khsx_fact_bag_process
WHERE date_in >= CURRENT_DATE - INTERVAL '7 days';

-- Time: ~2 seconds (dùng index!)
-- Result: ~20,000 rows, ~20MB

---

-- TEST 3: Check what Power BI is actually querying
-- Run this DURING Power BI refresh
SELECT pid, usename, application_name,
       now() - query_start as duration,
       LEFT(query, 200) as query
FROM pg_stat_activity
WHERE application_name = 'Mashup Engine'
  AND state = 'active'
ORDER BY query_start;
