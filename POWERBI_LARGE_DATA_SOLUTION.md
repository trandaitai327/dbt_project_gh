# Power BI Large Dataset Solution

## 🔴 VẤN ĐỀ THỰC SỰ

Power BI đang cố **load toàn bộ data** từ tables lớn:
- `test.khsx_fact_bag_process`: **11 GB**
- `airbyte_internal.public_raw__stream_tbldailyin`: **9 GB**
- Nhiều tables khác: 2-5 GB

→ **"Exception while reading from stream"** xảy ra khi transfer data quá lớn!

---

## ✅ GIẢI PHÁP HOÀN CHỈNH

### A. PostgreSQL Optimization (✅ ĐÃ ÁP DỤNG)

```sql
✅ shared_buffers = 2GB           (tăng từ 128MB)
✅ effective_cache_size = 6GB     (optimizer hints)
✅ work_mem = 64MB                (tăng từ 32MB)
✅ maintenance_work_mem = 512MB   (vacuum, index)
✅ statement_timeout = 0          (không limit query time)
✅ client_connection_check_interval = 10s
✅ TCP keepalive: 60s idle, 10s interval
```

### B. Power BI Configuration (⚠️ CẦN LÀM NGAY)

#### **1. Incremental Refresh (QUAN TRỌNG NHẤT!)**

Thay vì load 11GB mỗi lần, chỉ refresh data mới (VD: 7 ngày gần nhất)

**Cách setup trong Power BI Desktop**:

1. **Mở Power BI Desktop** → Click vào table lớn (VD: `khsx_fact_bag_process`)

2. **Tạo Parameters**:
   - Click **Manage Parameters** → **New Parameter**
   - Tạo `RangeStart`:
     - Name: `RangeStart`
     - Type: `Date/Time`
     - Current Value: `1/1/2020`
   - Tạo `RangeEnd`:
     - Name: `RangeEnd`
     - Type: `Date/Time`
     - Current Value: Today's date

3. **Apply Filter trong Query**:
   - Power Query Editor → Chọn table
   - Filter date column (VD: `created_date`, `process_date`)
   - Add filter: `>= RangeStart AND < RangeEnd`

   **M Code example**:
   ```m
   let
       Source = PostgreSQL.Database("172.17.90.120", "postgres"),
       FilteredRows = Table.SelectRows(Source, each [process_date] >= RangeStart and [process_date] < RangeEnd)
   in
       FilteredRows
   ```

4. **Setup Incremental Refresh**:
   - Right-click table → **Incremental refresh**
   - ✅ Store rows in the last: `365 days`
   - ✅ Refresh rows in the last: `7 days`
   - ✅ Detect data changes: Check nếu có
   - Click **Apply**

5. **Publish to Power BI Service**

**Kết quả**: Thay vì load 11GB, chỉ load ~200MB (7 ngày data)

---

#### **2. Query Folding (Optimization)**

Đảm bảo Power BI đẩy filters xuống PostgreSQL thay vì load tất cả lên memory.

**Check query folding**:
- Power Query Editor → Right-click step → **View Native Query**
- Nếu thấy SQL → ✅ Query folding works
- Nếu không thấy → ⚠️ Power BI đang load toàn bộ data

**Best practices**:
- ✅ Dùng native SQL queries
- ✅ Filter columns ở PostgreSQL level
- ❌ Không dùng custom columns trước khi filter
- ❌ Không merge/join trước khi filter

---

#### **3. Direct Query Mode (Alternative)**

Nếu Incremental Refresh không đủ, dùng **DirectQuery** thay vì **Import**:

**Advantages**:
- Không load data vào Power BI memory
- Luôn query real-time data
- Không có refresh timeout

**Disadvantages**:
- Chậm hơn khi xem reports
- Cần PostgreSQL performance tốt

**Cách setup**:
1. Get Data → PostgreSQL
2. Chọn **DirectQuery** thay vì Import
3. Build reports như bình thường

---

#### **4. Aggregations (Pre-summarize)**

Tạo aggregated tables trong PostgreSQL, Power BI chỉ load summary:

```sql
-- Example: Tạo daily summary thay vì detail
CREATE TABLE core.fact_bag_process_daily AS
SELECT
    DATE(process_date) as date,
    factory_code,
    COUNT(*) as total_bags,
    SUM(quantity) as total_quantity,
    AVG(efficiency) as avg_efficiency
FROM test.khsx_fact_bag_process
GROUP BY DATE(process_date), factory_code;

-- Index for performance
CREATE INDEX idx_daily_date ON core.fact_bag_process_daily(date);
```

Power BI load từ `fact_bag_process_daily` (vài MB) thay vì detail table (11GB).

---

### C. Power BI Gateway Settings

#### 1. Tăng Timeout
- Mở **Power BI Gateway** trên máy Gateway
- **Settings** → **Network**
- Increase **Query timeout**: từ 600s → **7200s** (2 giờ)

#### 2. Tăng Memory
Power BI Gateway settings:
```xml
<!-- C:\Program Files\On-premises data gateway\Microsoft.PowerBI.DataMovement.Pipeline.GatewayCore.dll.config -->
<add key="QueryTimeoutInSeconds" value="7200"/>
<add key="ADONetBufferSize" value="8388608"/> <!-- 8MB buffer -->
```

#### 3. Check Gateway Machine Resources
- RAM: Ít nhất **8GB** free khi refresh
- CPU: < 80% usage
- Network: Stable connection to 172.17.90.120:5432

---

## 🧪 TESTING STRATEGY

### Test 1: Small Table First
```sql
-- Create a small test view
CREATE VIEW test.vw_small_test AS
SELECT * FROM test.khsx_fact_bag_process
WHERE process_date >= CURRENT_DATE - INTERVAL '7 days'
LIMIT 10000;
```
Load `vw_small_test` trong Power BI → Should work perfectly!

### Test 2: Incremental Refresh với 7 ngày
Setup Incremental Refresh → Refresh only last 7 days → Should work!

### Test 3: Full Load (Last Resort)
Nếu cần full load, split thành multiple queries:
```m
// Load by year
let
    Years = {2023, 2024, 2025},
    LoadByYear = List.Transform(Years, each
        PostgreSQL.Database("172.17.90.120", "postgres"){[Name="khsx_fact_bag_process"]}?
        [Data]
    ),
    Combined = Table.Combine(LoadByYear)
in
    Combined
```

---

## 📊 RECOMMENDED ARCHITECTURE

### For Power BI Reports:

```
PostgreSQL (11GB detail table)
    ↓
    Materialized Views / Summary Tables (100MB)
    ↓
    Power BI Incremental Refresh (7 days = 10MB)
    ↓
    Power BI Reports (Fast!)
```

### Example Implementation:

```sql
-- 1. Tạo materialized view summarize theo ngày
CREATE MATERIALIZED VIEW core.mv_bag_process_daily AS
SELECT
    DATE(process_date) as date,
    factory_code,
    department,
    COUNT(*) as total_bags,
    SUM(quantity) as total_quantity,
    AVG(efficiency) as avg_efficiency,
    MAX(updated_at) as last_updated
FROM test.khsx_fact_bag_process
GROUP BY DATE(process_date), factory_code, department;

CREATE INDEX idx_mv_daily_date ON core.mv_bag_process_daily(date);

-- 2. Refresh materialized view hàng ngày (via Airflow)
REFRESH MATERIALIZED VIEW CONCURRENTLY core.mv_bag_process_daily;
```

**Power BI** connect tới `mv_bag_process_daily` thay vì detail table.

---

## ⚠️ TROUBLESHOOTING

### Nếu vẫn bị "Exception while reading from stream":

#### Check 1: Kiểm tra query Power BI đang chạy
```sql
-- Trên PostgreSQL
SELECT pid, usename, application_name, client_addr,
       now() - query_start as duration,
       LEFT(query, 200) as query
FROM pg_stat_activity
WHERE application_name = 'Mashup Engine'
  AND state != 'idle'
ORDER BY query_start;
```

Nếu thấy `SELECT * FROM large_table` không có WHERE → ⚠️ Đây là vấn đề!

#### Check 2: Kiểm tra data transfer size
```sql
-- Estimate size của query result
SELECT
    pg_size_pretty(
        pg_total_relation_size('test.khsx_fact_bag_process')
    ) as table_size,
    COUNT(*) as row_count
FROM test.khsx_fact_bag_process;
```

Nếu > 1GB → **Phải dùng Incremental Refresh!**

#### Check 3: Network bandwidth
```bash
# Test network speed từ Gateway machine
iperf3 -c 172.17.90.120 -p 5201

# Should be > 100 Mbps
```

#### Check 4: Gateway Logs
```
C:\Users\<User>\AppData\Local\Microsoft\On-premises data gateway\GatewayLogs\
```
Tìm errors liên quan đến PostgreSQL connection.

---

## 🎯 ACTION PLAN

### Immediate (Làm ngay):

1. ✅ **Setup Incremental Refresh** cho tables lớn (>1GB)
2. ✅ **Test với table nhỏ** trước (< 100MB)
3. ✅ **Tăng Gateway timeout** lên 7200s

### Short-term (Trong tuần):

1. 📊 **Tạo summary tables/views** cho reports thường xuyên
2. 🔄 **Thiết lập Airflow DAG** refresh materialized views
3. 📈 **Monitor query performance** qua pg_stat_activity

### Long-term (Trong tháng):

1. 🏗️ **Data mart layer**: Pre-aggregate data cho Power BI
2. 📦 **Partitioning**: Partition large tables theo date
3. 🚀 **Caching layer**: Redis/Memcached cho frequently accessed data

---

## 📝 CONFIGURATION SUMMARY

### PostgreSQL (pg-dwh):
```
Max Connections: 300
Shared Buffers: 2GB
Work Memory: 64MB
Effective Cache: 6GB
TCP Keepalive: 60s/10s/6
Client Connection Check: 10s
```

### System (172.17.90.120):
```
tcp_keepalive_time = 60
tcp_keepalive_intvl = 10
tcp_keepalive_probes = 6
```

### Power BI:
```
Mode: Import với Incremental Refresh
Refresh Range: 7 days
Archive: 365 days
Gateway Timeout: 7200s
```

---

## 📞 NEXT STEPS

1. **Setup Incremental Refresh** trong Power BI Desktop
2. **Test refresh** với 7 ngày data
3. **Publish** lên Power BI Service
4. **Schedule refresh** (mỗi ngày 1 lần)
5. **Monitor** refresh success rate

**Nếu cần help setup Incremental Refresh, share screen/screenshots và tôi sẽ guide chi tiết!**
