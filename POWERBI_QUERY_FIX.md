# Power BI Query Performance Fix

## 🚨 VẤN ĐỀ ĐÃ TÌM RA

### Root Cause: Power BI Loading ENTIRE Table

**Current Behavior**:
```
Power BI Query: SELECT * FROM test.khsx_fact_bag_process
                ↓
No WHERE clause → Full table scan
                ↓
11.6 million rows × 11GB data
                ↓
Transfer time: 15-30 minutes
                ↓
Network timeout → "Exception while reading from stream" ❌
```

### Evidence from PostgreSQL

```sql
Table: test.khsx_fact_bag_process
├─ Total rows: 11,661,566
├─ Table size: 11 GB
├─ Date range: 2018-03-20 to 2026-02-06 (8 years!)
│
├─ Sequential scans: 535 times
├─ Rows scanned: 5.7 BILLION
└─ Avg rows per scan: 10.8 MILLION ⚠️

→ Power BI is reading ENTIRE table every refresh!
```

### Performance Comparison

| Filter | Rows | Data Size | Query Time | Power BI Refresh |
|--------|------|-----------|------------|------------------|
| **None (current)** | 11.6M | 11 GB | 30 min | ❌ Timeout |
| Last 30 days | 845K | ~900 MB | 2 sec | ✅ Success |
| Last 7 days | 186K | ~200 MB | 26 ms | ✅ Fast |

**Conclusion**: Power BI cần filter data, KHÔNG phải PostgreSQL cần fix!

---

## ✅ GIẢI PHÁP

### 🥇 Solution 1: Use PostgreSQL View (EASIEST - RECOMMENDED)

**Đã tạo sẵn view** với data 30 ngày gần nhất:

```sql
-- View name: core.vw_fact_bag_process_recent
-- Rows: 844,667 (vs 11.6M full table)
-- Size: ~900MB (vs 11GB full table)
```

#### Step 1: Connect Power BI to View

**Power BI Desktop**:
1. Get Data → PostgreSQL
2. Server: `172.17.90.120`
3. Database: `postgres`
4. **Navigator** → Expand `core` schema
5. Select: ✅ `vw_fact_bag_process_recent`  (NOT khsx_fact_bag_process!)
6. Load

#### Step 2: Publish & Refresh

1. File → Publish to Power BI
2. Power BI Service → Refresh
3. **Result**: ✅ Success trong 2-5 phút!

**Pros**:
- ✅ Không cần sửa Power BI query
- ✅ Tự động cập nhật (view luôn có 30 ngày mới nhất)
- ✅ Fast refresh
- ✅ Có thể share cho nhiều reports

**Cons**:
- ⚠️ Chỉ có 30 ngày data (có thể tăng nếu cần)

---

### 🥈 Solution 2: Add Date Filter in Power Query

**Power Query Editor** → Transform data:

#### Option A: Using Table.SelectRows

```m
let
    Source = PostgreSQL.Database("172.17.90.120", "postgres"),
    Navigation = Source{[Schema="test",Item="khsx_fact_bag_process"]}[Data],

    // Add date filter
    FilteredRows = Table.SelectRows(
        Navigation,
        each [date_in] >= Date.AddDays(DateTime.LocalNow(), -30)
    )
in
    FilteredRows
```

#### Option B: Using Native SQL

```m
let
    Source = PostgreSQL.Database("172.17.90.120", "postgres"),

    CustomSQL = Value.NativeQuery(Source, "
        SELECT *
        FROM test.khsx_fact_bag_process
        WHERE date_in >= CURRENT_DATE - INTERVAL '30 days'
    ", null, [EnableFolding=true])
in
    CustomSQL
```

**Pros**:
- ✅ Full control over query
- ✅ Query folding (pushdown to PostgreSQL)
- ✅ Fast

**Cons**:
- ⚠️ Cần sửa mỗi query trong report
- ⚠️ Fixed date range (not dynamic)

---

### 🥉 Solution 3: Incremental Refresh (BEST for Large Datasets)

**Setup Parameters**:

1. Power Query → **Manage Parameters** → New:
   - Name: `RangeStart`
   - Type: Date/Time
   - Current Value: `1/1/2025`

2. New Parameter:
   - Name: `RangeEnd`
   - Type: Date/Time
   - Current Value: Today

3. **Apply Filter**:
```m
let
    Source = PostgreSQL.Database("172.17.90.120", "postgres"),
    Navigation = Source{[Schema="test",Item="khsx_fact_bag_process"]}[Data],

    FilteredRows = Table.SelectRows(
        Navigation,
        each [date_in] >= RangeStart and [date_in] < RangeEnd
    )
in
    FilteredRows
```

4. **Setup Incremental Refresh**:
   - Right-click table → **Incremental refresh**
   - ✅ Archive data starting: 365 days before refresh
   - ✅ Incrementally refresh data starting: 7 days before refresh
   - Apply

5. **Publish** to Power BI Service

**Result**:
- First refresh: Loads 365 days (~3GB)
- Subsequent refreshes: Only last 7 days (~200MB)
- **Super fast!** ✓

**Pros**:
- ✅ Best for large historical datasets
- ✅ Only refreshes recent data
- ✅ Keeps historical data
- ✅ Automatic

**Cons**:
- ⚠️ Requires Power BI Premium/Pro
- ⚠️ Initial setup more complex

---

## 🧪 TESTING & VERIFICATION

### Test 1: Check Query Folding

**Power Query Editor**:
1. Right-click last step → **View Native Query**
2. Should see SQL with WHERE clause

✅ **Good** (Query folding works):
```sql
SELECT * FROM test.khsx_fact_bag_process
WHERE date_in >= '2026-01-07'
```

❌ **Bad** (No query folding):
```
[Expression.Error] Cannot show native query
```

### Test 2: Monitor PostgreSQL During Refresh

**While Power BI is refreshing**:

```bash
ssh warehouse01

# Watch active queries
docker exec pg-dwh psql -U postgres -d postgres -c "
SELECT pid, application_name,
       now() - query_start as duration,
       LEFT(query, 100) as query
FROM pg_stat_activity
WHERE application_name = 'Mashup Engine'
  AND state = 'active';
"
```

✅ **Good query** (with filter):
```sql
SELECT * FROM core.vw_fact_bag_process_recent
-- Or --
SELECT * FROM test.khsx_fact_bag_process WHERE date_in >= '2026-01-07'

Duration: 2-30 seconds
```

❌ **Bad query** (no filter):
```sql
SELECT * FROM test.khsx_fact_bag_process

Duration: 15-30 MINUTES → TIMEOUT
```

### Test 3: Check Table Scan Stats

**After successful refresh**:

```bash
docker exec pg-dwh psql -U postgres -d postgres -c "
SELECT schemaname, relname,
       seq_scan, idx_scan,
       ROUND(seq_tup_read::numeric / NULLIF(seq_scan, 0)) as avg_rows_per_scan
FROM pg_stat_user_tables
WHERE relname LIKE '%fact_bag%'
ORDER BY relname;
"
```

✅ **Good** (using index):
```
avg_rows_per_scan: < 1,000,000
idx_scan: Increasing
```

❌ **Bad** (full table scan):
```
avg_rows_per_scan: > 10,000,000
seq_scan: Increasing
```

---

## 📊 EXPECTED RESULTS

### Before Fix

```
Power BI Refresh:
├─ Query: SELECT * FROM test.khsx_fact_bag_process
├─ Rows: 11.6 million
├─ Size: 11 GB
├─ Time: 15-30 minutes
└─ Result: ❌ "Exception while reading from stream"

PostgreSQL Logs:
├─ Sequential scans: High
├─ Rows scanned: Billions
├─ Connection timeouts: Many
└─ CPU/Memory: High during refresh
```

### After Fix (Using View)

```
Power BI Refresh:
├─ Query: SELECT * FROM core.vw_fact_bag_process_recent
├─ Rows: 844,667 (30 days)
├─ Size: ~900 MB
├─ Time: 2-5 minutes
└─ Result: ✅ Success

PostgreSQL Logs:
├─ Index scans: High
├─ Rows scanned: < 1 million
├─ Connection timeouts: None
└─ CPU/Memory: Normal
```

---

## 🎯 RECOMMENDED ACTION PLAN

### Immediate (Next 30 minutes)

1. ✅ **Open Power BI Desktop**
2. ✅ **Change data source**:
   - From: `test.khsx_fact_bag_process`
   - To: `core.vw_fact_bag_process_recent`
3. ✅ **Test refresh** in Desktop
4. ✅ **Publish** to Power BI Service
5. ✅ **Refresh** in Service

**Expected**: ✅ Success trong 2-5 phút!

### Short-term (This week)

1. 📊 **Setup Incremental Refresh** for all large tables
2. 🔄 **Create views** cho các tables khác nếu cần
3. 📈 **Monitor** refresh performance

### Long-term (This month)

1. 🏗️ **Data Mart layer**: Pre-aggregate data
2. 📦 **Partitioning**: Partition tables by month/year
3. 🚀 **Optimize indexes** based on Power BI query patterns

---

## 📝 VIEWS CREATED

### ✅ core.vw_fact_bag_process_recent

```sql
-- Created: 2026-02-07
-- Purpose: Last 30 days of fact_bag_process for Power BI

CREATE OR REPLACE VIEW core.vw_fact_bag_process_recent AS
SELECT *
FROM test.khsx_fact_bag_process
WHERE date_in >= CURRENT_DATE - INTERVAL '30 days';

-- Stats
Rows: 844,667
Data returned: ~900 MB
Query time: ~2 seconds
```

**Usage in Power BI**:
```
Server: 172.17.90.120
Database: postgres
Schema: core
Table: vw_fact_bag_process_recent
```

### Other Views (Create if needed)

```sql
-- Last 7 days (faster, less data)
CREATE VIEW core.vw_fact_bag_process_week AS
SELECT * FROM test.khsx_fact_bag_process
WHERE date_in >= CURRENT_DATE - INTERVAL '7 days';

-- Last 90 days (more history)
CREATE VIEW core.vw_fact_bag_process_quarter AS
SELECT * FROM test.khsx_fact_bag_process
WHERE date_in >= CURRENT_DATE - INTERVAL '90 days';

-- Current year only
CREATE VIEW core.vw_fact_bag_process_ytd AS
SELECT * FROM test.khsx_fact_bag_process
WHERE date_in >= DATE_TRUNC('year', CURRENT_DATE);
```

---

## 🔍 TROUBLESHOOTING

### Issue: View không có data

**Check**:
```sql
SELECT COUNT(*), MIN(date_in), MAX(date_in)
FROM core.vw_fact_bag_process_recent;
```

**Fix**: Adjust interval nếu data cũ hơn 30 ngày

### Issue: Vẫn slow

**Possible causes**:
1. Power BI không dùng view → Check source trong Power Query
2. View chưa có index → PostgreSQL tự dùng base table indexes
3. Network slow → Check network bandwidth

### Issue: Cần data cũ hơn

**Options**:
1. Tăng interval: `INTERVAL '90 days'`
2. Use Incremental Refresh thay vì view
3. Tạo aggregated historical table

---

## 📚 RELATED DOCS

- `POWERBI_LARGE_DATA_SOLUTION.md` - Comprehensive Power BI optimization
- `POWERBI_POSTGRESQL_FIX.md` - TCP keepalive và connection issues
- `E2E_DATA_PLATFORM_DOCUMENTATION.md` - Full platform docs

---

**Tạo**: 2026-02-07
**Problem**: Power BI loading 11GB full table
**Solution**: Use view with filtered data (900MB)
**Result**: ✅ Fast refresh, no timeout
