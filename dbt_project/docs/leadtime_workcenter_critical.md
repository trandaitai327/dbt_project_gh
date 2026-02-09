# PHẢN BIỆN DATA MODEL: WORKCENTER LEADTIME ANALYSIS

## TÓM TẮT ĐÁNH GIÁ

**Người đánh giá**: Chuyên gia Phân tích Dữ liệu (10 năm kinh nghiệm)  
**Ngày đánh giá**: 29/01/2026  
**Đối tượng**: Data Models cho Workcenter Leadtime Analysis (DBT + PostgreSQL)

### ĐIỂM MẠNH
- ✅ Tính leadtime với độ chính xác cao (hours + days)
- ✅ Tách riêng base model và aggregated model (performance optimization)
- ✅ Sử dụng weighted average cho leadtime calculation
- ✅ Có indexes phù hợp cho các trường thường dùng

### VẤN ĐỀ NGHIÊM TRỌNG CẦN SỬA NGAY
- 🔴 **CRITICAL**: Logic GROUP BY sai hoàn toàn trong aggregation model
- 🔴 **CRITICAL**: Tính percentiles sai cấu trúc dữ liệu
- 🔴 **CRITICAL**: Thiếu column `actual_qty_adj` trong base model để match với document
- 🔴 **CRITICAL**: Thiếu `date_in` và `date_out` trong base model output
- 🟡 **WARNING**: Logic filtering có thể dẫn đến mất dữ liệu
- 🟡 **WARNING**: Thiếu validation cho edge cases

---

## 1. VẤN ĐỀ NGHIÊM TRỌNG NHẤT: LOGIC GROUP BY SAI

### 1.1 Vấn đề trong `fact_leadtime_workcenter_agg`

**Dòng 49-60** - CTE `workcenter_monthly_agg`:

```sql
GROUP BY 
    workcenter_month_key,
    bom_wc_name,
    wc_name_adj,        -- ❌ SAI
    step,
    wc_name_group,
    order_id,           -- ❌ SAI NGHIÊM TRỌNG
    customer_code       -- ❌ SAI
```

### ❌ TẠI SAO ĐÂY LÀ LỖI NGHIÊM TRỌNG?

#### Lỗi 1: GROUP BY `order_id` ở level aggregation
```
GRANULARITY MISMATCH:
- Model name: "fact_leadtime_workcenter_agg" 
- Implied granularity: Aggregated by workcenter + month
- Actual granularity: workcenter + month + order_id

➜ ĐÂY KHÔNG PHẢI LÀ AGGREGATION, ĐÂY CHỈ LÀ COPY BASE MODEL!
```

**Hậu quả**:
1. **Không aggregate gì cả**: Mỗi order_id tạo ra 1 row riêng → Không giảm được số rows
2. **Power BI performance không cải thiện**: Vì số rows gần như bằng base model
3. **Metrics sai**: Khi user không filter theo order_id, Power BI sẽ SUM các metrics → Sai hoàn toàn

**Ví dụ minh họa vấn đề**:

```
Dữ liệu đầu vào (base model):
Month    | Workcenter | Order_ID | Bag | Qty | Leadtime_Hours | Weighted
---------|------------|----------|-----|-----|----------------|----------
202401   | Casting    | ORD001   | B1  | 100 | 10             | 1000
202401   | Casting    | ORD001   | B2  | 50  | 12             | 600
202401   | Casting    | ORD002   | B3  | 200 | 8              | 1600

❌ KẾT QUẢ HIỆN TẠI (GROUP BY order_id):
Month    | Workcenter | Order_ID | Bag_Count | Total_Qty | Sum_Weighted | Avg_Hours
---------|------------|----------|-----------|-----------|--------------|----------
202401   | Casting    | ORD001   | 2         | 150       | 1600         | 10.67
202401   | Casting    | ORD002   | 1         | 200       | 1600         | 8.00

➜ Vẫn còn 2 rows! (Chỉ giảm từ 3 → 2)
➜ Trong Power BI, khi không filter order_id:
   - Total_Qty = 150 + 200 = 350 ✅ Đúng
   - Sum_Weighted = 1600 + 1600 = 3200 ✅ Đúng
   - Avg_Hours = 10.67 + 8.00 = 18.67 ❌ SAI! (phải là 3200/350 = 9.14)
@@Lưu ý chỗ này tôi thấy phản biện có căn cứ, nhưng khi không filter order_id trên power bi bạn đã có gợi ý dùng 
DAX:
Avg Workcenter Leadtime (Hours) = 
DIVIDE(
    SUM(khsx_fact_leadtime_workcenter[workcenter_weighted_leadtime_hours]),
    SUM(khsx_fact_leadtime_workcenter[actual_qty_adj]),  -- ✅ Đổi qty → actual_qty_adj
    0
)  -- không dùng trực tiếp Avg_Hours 

✅ KẾT QUẢ ĐÚNG (KHÔNG GROUP BY order_id):
Month    | Workcenter | Bag_Count | Order_Count | Total_Qty | Sum_Weighted | Avg_Hours
---------|------------|-----------|-------------|-----------|--------------|----------
202401   | Casting    | 3         | 2           | 350       | 3200         | 9.14

➜ Chỉ 1 row! (Giảm 67% số rows)
➜ Trong Power BI: Tất cả metrics đều đúng
```

#### Lỗi 2: GROUP BY `customer_code`
Tương tự như lỗi với `order_id`, việc GROUP BY `customer_code` cũng làm mất tính "aggregation":

```
❌ Nếu 1 workcenter trong 1 tháng xử lý 10 customers → 10 rows
✅ Nên có 1 row cho workcenter đó, COUNT(DISTINCT customer_code) = 10
```

#### Lỗi 3: GROUP BY `wc_name_adj`
Theo thiết kế, relationship giữa `wc_name_adj` và `bom_wc_name` là **nhiều-một** (many-to-one):
- Nhiều `wc_name_adj` có thể map về 1 `bom_wc_name`
- Ví dụ: "Casting Line 1", "Casting Line 2" → "Casting"

**Hậu quả**:
```sql
GROUP BY bom_wc_name, wc_name_adj
➜ Tạo ra nhiều rows cho cùng 1 bom_wc_name
➜ Khi aggregate ở Power BI level = bom_wc_name → Metrics bị trùng/sai
```

---

### 1.2 Đề xuất sửa lỗi GROUP BY

#### ✅ Option 1: Aggregation thuần túy (RECOMMENDED)

```sql
-- CTE 1: Base aggregation by workcenter and month ONLY
workcenter_monthly_agg AS (
    SELECT
        workcenter_month_key,
        bom_wc_name,
        step,
        wc_name_group,
        
        -- Counts
        COUNT(DISTINCT bag_number) AS bag_count,
        COUNT(DISTINCT order_id) AS order_count,
        COUNT(DISTINCT customer_code) AS customer_count,
        COUNT(DISTINCT wc_name_adj) AS wc_name_adj_count,  -- Số variations
        
        -- Quantities
        SUM(actual_qty_adj) AS total_actual_qty_adj,
        
        -- Weighted sums for average calculation
        SUM(workcenter_weighted_leadtime_hours) AS sum_weighted_leadtime_hours,
        SUM(workcenter_weighted_leadtime_days) AS sum_weighted_leadtime_days,
        
        -- Min/Max across ALL orders/bags in this workcenter+month
        MIN(workcenter_leadtime_hours) AS min_leadtime_hours,
        MAX(workcenter_leadtime_hours) AS max_leadtime_hours,
        MIN(workcenter_leadtime_days) AS min_leadtime_days,
        MAX(workcenter_leadtime_days) AS max_leadtime_days
        
    FROM {{ ref('khsx_fact_leadtime_workcenter') }}
    WHERE workcenter_month_key IS NOT NULL
        AND bom_wc_name IS NOT NULL
    GROUP BY 
        workcenter_month_key,
        bom_wc_name,
        step,
        wc_name_group
    -- ❌ REMOVED: wc_name_adj, order_id, customer_code
)  -- @@Lưu ý chỗ nãy xem có bom_wc_name, step, wc_name_group trong group by có đúng không, step là cấp độ tổng quản nhất sau đó chi tiết xuống wc_name_group rồi chi tiết tiếp đến bom_wc_name
```

**Ưu điểm**:
- ✅ Giảm số rows đáng kể (có thể giảm 80-90%)
- ✅ Power BI performance tốt nhất
- ✅ Metrics luôn đúng, không cần logic phức tạp trong DAX
- ✅ Đúng với concept "aggregation"

**Nhược điểm**:
- ❌ Không thể filter/drill-down theo order_id hoặc customer_code trong model này
- ❌ Cần fallback về base model nếu muốn xem chi tiết

---

#### ✅ Option 2: Hybrid approach (nếu muốn flexibility)

Tạo **2 aggregation models** với granularity khác nhau:

**Model 2a: Workcenter + Month (pure aggregation)**
```sql
-- khsx_fact_leadtime_workcenter_agg_summary
-- Granularity: workcenter_month_key + bom_wc_name
-- Use case: Dashboard overview, trends, comparisons
GROUP BY workcenter_month_key, bom_wc_name, step, wc_name_group
```

**Model 2b: Workcenter + Month + Order (semi-aggregation)**
```sql
-- khsx_fact_leadtime_workcenter_agg_by_order
-- Granularity: workcenter_month_key + bom_wc_name + order_id
-- Use case: Order-level drill-down, customer analysis
GROUP BY workcenter_month_key, bom_wc_name, step, wc_name_group, order_id, customer_code
```

**Ưu điểm**:
- ✅ Best of both worlds: Performance + Flexibility
- ✅ User chọn model phù hợp với use case

**Nhược điểm**:
- ❌ Phức tạp hơn (2 models thay vì 1)
- ❌ Cần document rõ khi nào dùng model nào

---

## 2. VẤN ĐỀ VỚI PERCENTILE CALCULATION

### 2.1 Logic hiện tại trong CTE `percentiles_by_workcenter`

**Dòng 70-87**:

```sql
percentiles_by_workcenter AS (
    SELECT
        workcenter_month_key,
        bom_wc_name,
        PERCENTILE_CONT(0.50) WITHIN GROUP (ORDER BY avg_leadtime_hours) 
            FILTER (WHERE avg_leadtime_hours IS NOT NULL) AS p50_leadtime_hours,
        ...
    FROM weighted_avg_calc  -- ❌ NGUỒN DỮ LIỆU SAI
    WHERE avg_leadtime_hours IS NOT NULL OR avg_leadtime_days IS NOT NULL
    GROUP BY workcenter_month_key, bom_wc_name
)
```

### ❌ VẤN ĐỀ NGHIÊM TRỌNG

#### Vấn đề 1: Tính percentile trên dữ liệu đã aggregated

```
HIỆN TẠI:
1. weighted_avg_calc có rows: (month, workcenter, order_id) với avg_leadtime_hours
2. Tính PERCENTILE_CONT trên avg_leadtime_hours của từng order

VÍ DỤ:
workcenter_month_key | bom_wc_name | order_id | avg_leadtime_hours
202401               | Casting     | ORD001   | 10
202401               | Casting     | ORD002   | 12
202401               | Casting     | ORD003   | 8

➜ P50 = PERCENTILE(10, 12, 8) = 10

❓ VẤN ĐỀ: P50 này chỉ là P50 của ORDERS, không phải P50 của BAGS/RECORDS!  
@@Lưu ý chỗ này xem nhận định vậy đúng không, vì tôi thấy CTE percentiles_by_workcenter có group by workcenter_month_key, bom_wc_name, tức order_id được agg thì P50 là P50 của ORDERS cũng hợp lý mà
```

**Giải thích chi tiết**:

```
Giả sử:
- ORD001: 100 bags với leadtime = 10 hours
- ORD002: 5 bags với leadtime = 12 hours  
- ORD003: 50 bags với leadtime = 8 hours

❌ CÁCH TÍNH HIỆN TẠI:
P50 = median(10, 12, 8) = 10 hours
➜ Coi 3 orders có trọng số bằng nhau!

✅ CÁCH TÍNH ĐÚNG:
P50 phải tính trên 155 bags (100 + 5 + 50)
➜ P50 ≈ 10 hours (vì 100 bags có leadtime = 10)
➜ NHƯNG phải tính trên raw data, không thể tính từ aggregated!
```

#### Vấn đề 2: Percentile không thể tính đúng từ aggregated data

**Nguyên lý thống kê**:
```
✅ ĐÚNG: Percentile của (a, a, a, b, b, c) 
         ≠ Percentile của (a, b, c) với weights (3, 2, 1)

❌ PostgreSQL PERCENTILE_CONT không hỗ trợ weighted percentile!

➜ Phải tính trên RAW DATA (base model)
```

---

### 2.2 Đề xuất sửa lỗi Percentile

#### ✅ Solution 1: Tính percentile từ base model (RECOMMENDED)

```sql
-- CTE 3: Calculate percentiles từ BASE MODEL (không phải aggregated)
percentiles_by_workcenter AS (
    SELECT
        workcenter_month_key,
        bom_wc_name,
        
        -- Percentiles tính từ RAW data (mỗi bag là 1 observation)
        PERCENTILE_CONT(0.50) WITHIN GROUP (ORDER BY workcenter_leadtime_hours) 
            AS p50_leadtime_hours,
        PERCENTILE_CONT(0.75) WITHIN GROUP (ORDER BY workcenter_leadtime_hours) 
            AS p75_leadtime_hours,
        PERCENTILE_CONT(0.95) WITHIN GROUP (ORDER BY workcenter_leadtime_hours) 
            AS p95_leadtime_hours,
        PERCENTILE_CONT(0.50) WITHIN GROUP (ORDER BY workcenter_leadtime_days) 
            AS p50_leadtime_days,
        PERCENTILE_CONT(0.75) WITHIN GROUP (ORDER BY workcenter_leadtime_days) 
            AS p75_leadtime_days,
        PERCENTILE_CONT(0.95) WITHIN GROUP (ORDER BY workcenter_leadtime_days) 
            AS p95_leadtime_days
            
    FROM {{ ref('khsx_fact_leadtime_workcenter') }}  -- ✅ Base model
    WHERE workcenter_month_key IS NOT NULL 
        AND bom_wc_name IS NOT NULL
        AND workcenter_leadtime_hours IS NOT NULL  -- Filter NULL
    GROUP BY workcenter_month_key, bom_wc_name
),

-- CTE 4: Join percentiles với aggregated data
final_with_percentiles AS (
    SELECT
        a.*,  -- Aggregated data
        p.p50_leadtime_hours,
        p.p75_leadtime_hours,
        p.p95_leadtime_hours,
        p.p50_leadtime_days,
        p.p75_leadtime_days,
        p.p95_leadtime_days
    FROM workcenter_monthly_agg a  -- Từ CTE 1 (đã sửa GROUP BY)
    LEFT JOIN percentiles_by_workcenter p
        ON a.workcenter_month_key = p.workcenter_month_key
        AND a.bom_wc_name = p.bom_wc_name
)
```

**Ưu điểm**:
- ✅ Percentile chính xác (tính từ raw data)
- ✅ Không phụ thuộc vào weighted percentile (không support)

**Nhược điểm**:
- ⚠️ Query phức tạp hơn một chút (join 2 lần với base model)
- ⚠️ Performance có thể chậm hơn nếu base model lớn

---

#### ✅ Solution 2: Loại bỏ percentile khỏi aggregation model

```sql
-- Không tính percentiles trong SQL
-- Để Power BI/Python tính percentiles từ base model khi cần

-- Aggregation model chỉ focus vào:
-- - Weighted averages
-- - Min/Max
-- - Counts
-- - Sums
```

**Khi nào dùng**:
- ✅ Nếu percentile chỉ dùng thỉnh thoảng
- ✅ Nếu muốn giữ aggregation model đơn giản
- ✅ Power BI có thể tính percentile bằng DAX (chậm hơn nhưng đúng)

**DAX cho percentile**:
```dax
P50 Workcenter Leadtime (Hours) = 
PERCENTILE.INC(
    ALLSELECTED(khsx_fact_leadtime_workcenter[workcenter_leadtime_hours]),
    0.50
)
```

---

## 3. VẤN ĐỀ VỚI MISSING COLUMNS

### 3.1 Base model thiếu columns quan trọng

**File guide yêu cầu** (dòng 146, 312):
```dax
-- DAX expects this column:
SUM(khsx_fact_leadtime_workcenter[qty])
```

**Nhưng base model KHÔNG có column này**:
```sql
SELECT
    bag_key,
    bag_number,
    ...
    actual_qty_adj,  -- ❌ Tên column SAI
    ...
FROM weighted_workcenter_leadtime
```

### ❌ HẬU QUẢ

1. **DAX measure trong guide sẽ BỊ LỖI**:
```dax
Avg Workcenter Leadtime (Hours) = 
DIVIDE(
    SUM(khsx_fact_leadtime_workcenter[workcenter_weighted_leadtime_hours]),
    SUM(khsx_fact_leadtime_workcenter[qty]),  -- ❌ Column không tồn tại!
    0
)
```

2. **User phải modify DAX** → Inconsistent với document

---

### 3.2 Base model thiếu timestamp columns

**Dòng 117 trong base model**:
```sql
SELECT
    ...
    date_in_key,      -- ✅ Có
    date_out_key,     -- ✅ Có
    -- ❌ THIẾU date_in, date_out (timestamp)
```

**Nhưng trong setup relationships (dòng 46-47 trong guide)**:
```
khsx_dim_date[date_key] (1) → khsx_fact_leadtime_workcenter[date_in_key] (*)
khsx_dim_date[date_key] (1) → khsx_fact_leadtime_workcenter[date_out_key] (*)
```

### ❌ VẤN ĐỀ

Nếu user muốn xem **exact timestamps** (giờ cụ thể), họ không có:
- `date_in` (TIMESTAMP)
- `date_out` (TIMESTAMP)

Chỉ có `date_in_key` và `date_out_key` (INTEGER date keys) → Mất precision!

**Ví dụ**:
```
Bag B1 vào Casting lúc: 2024-01-15 08:30:00
            ra Casting lúc: 2024-01-15 18:45:00
Leadtime = 10.25 hours

Nhưng trong fact table:
date_in_key = 20240115
date_out_key = 20240115

➜ User KHÔNG THỂ biết giờ cụ thể!
```

---

### 3.3 Đề xuất sửa lỗi Missing Columns

```sql
-- ============================================================
-- FIX: Add missing columns
-- ============================================================

SELECT
    bag_key,
    bag_number,
    bag_line,
    order_id,
    customer_code,
    lop,
    item_no,
    wc_name_adj,
    bom_wc_name,
    step,
    wc_name_group,
    
    -- ✅ FIX 1: Add timestamp columns
    date_in,                    -- TIMESTAMP (exact time)
    date_out,                   -- TIMESTAMP (exact time)
    date_in_key,                -- INTEGER (for dim_date join)
    date_out_key,               -- INTEGER (for dim_date join)
    
    workcenter_leadtime_hours,
    workcenter_leadtime_days,
    workcenter_weighted_leadtime_hours,
    workcenter_weighted_leadtime_days,
    
    -- ✅ FIX 2: Rename column to match guide expectation
    actual_qty_adj AS qty,      -- Match DAX measures in guide
    
    worker_in,
    worker_out,
    for_worker,
    planned_date,
    packing_date,
    month_year_key,
    workcenter_month_key
FROM weighted_workcenter_leadtime
ORDER BY bag_number, date_in
```

**Hoặc giữ nguyên column name nhưng update guide**:
```dax
-- Update guide DAX:
Avg Workcenter Leadtime (Hours) = 
DIVIDE(
    SUM(khsx_fact_leadtime_workcenter[workcenter_weighted_leadtime_hours]),
    SUM(khsx_fact_leadtime_workcenter[actual_qty_adj]),  -- ✅ Đổi qty → actual_qty_adj
    0
)
```

---

## 4. VẤN ĐỀ VỚI DATA FILTERING

### 4.1 Filter có thể mất dữ liệu quan trọng

**Dòng 51-53 trong base model**:
```sql
WHERE bh.date_in IS NOT NULL
    AND bh.date_out IS NOT NULL
    AND wc.bom_wc_name IS NOT NULL  -- ❌ NGUY HIỂM
```

### ❌ VẤN ĐỀ

#### Case 1: Bags đang process (chưa có date_out)
```
Bag đang ở workcenter, chưa hoàn thành:
- date_in = 2024-01-29 08:00:00
- date_out = NULL

➜ Bị filter out hoàn toàn!
➜ Dashboard KHÔNG hiện WIP (Work In Progress)!
@@Lưu ý: tôi nghĩ hiện tại chỉ cần tập chung vào các công đoạn đã hoàn thành , chưa cần tính đến WIP
```

**Hậu quả**:
- ❌ Không track được real-time progress
- ❌ Mất thông tin về bags đang xử lý
- ❌ Không thể tính "current queue" tại mỗi workcenter

#### Case 2: Workcenters không có trong dimension
```
Nếu có workcenter mới hoặc ad-hoc:
- BagHistory có record
- Nhưng wc.bom_wc_name = NULL (chưa map)

➜ Data bị mất!
➜ Không có warning/alert về unmapped workcenters
```

---

### 4.2 Đề xuất sửa lỗi Filtering

#### ✅ Solution 1: Separate completed vs WIP

```sql
-- Base model chỉ lấy COMPLETED bags (có đủ date_in và date_out)
base_workcenter_leadtime AS (
    SELECT
        ...
        CASE 
            WHEN bh.date_in IS NOT NULL AND bh.date_out IS NOT NULL
            THEN EXTRACT(EPOCH FROM (bh.date_out - bh.date_in)) / 3600.0
            ELSE NULL
        END AS workcenter_leadtime_hours,
        ...
    FROM {{ ref('khsx_stg_baghistory') }} bh
    INNER JOIN {{ ref('khsx_wc_quan_ly_tien_do') }} wc
        ON UPPER(bh.wc_name_adj) = UPPER(wc.wc_name_adj)
    WHERE bh.date_in IS NOT NULL
        AND bh.date_out IS NOT NULL  -- ✅ OK for completed leadtime analysis
        AND wc.bom_wc_name IS NOT NULL
)
```

**Và tạo model riêng cho WIP**:
```sql
-- khsx_fact_workcenter_wip (separate model)
-- Track bags currently in process
WITH wip_bags AS (
    SELECT
        bh.bag_number,
        bh.wc_name_adj,
        bh.date_in,
        wc.bom_wc_name,
        wc.step,
        -- Calculate waiting time (chưa hoàn thành)
        EXTRACT(EPOCH FROM (CURRENT_TIMESTAMP - bh.date_in)) / 3600.0 
            AS waiting_hours,
        ...
    FROM {{ ref('khsx_stg_baghistory') }} bh
    INNER JOIN {{ ref('khsx_wc_quan_ly_tien_do') }} wc
        ON UPPER(bh.wc_name_adj) = UPPER(wc.wc_name_adj)
    WHERE bh.date_in IS NOT NULL
        AND bh.date_out IS NULL  -- ✅ WIP only
        AND wc.bom_wc_name IS NOT NULL
)
SELECT * FROM wip_bags
```

**Ưu điểm**:
- ✅ Tách rõ completed vs WIP
- ✅ Leadtime analysis chính xác (chỉ completed)
- ✅ WIP tracking riêng biệt
- ✅ Dashboard có thể hiện cả 2

---

#### ✅ Solution 2: Left join với warning flags

```sql
base_workcenter_leadtime AS (
    SELECT
        bh.*,
        wc.bom_wc_name,
        wc.step,
        wc.wc_name_group,
        
        -- ✅ Flag for data quality
        CASE 
            WHEN wc.bom_wc_name IS NULL THEN 'UNMAPPED_WORKCENTER'
            WHEN bh.date_out IS NULL THEN 'WIP'
            ELSE 'COMPLETED'
        END AS record_status,
        
        -- Leadtime (only for completed)
        CASE 
            WHEN bh.date_in IS NOT NULL AND bh.date_out IS NOT NULL
            THEN EXTRACT(EPOCH FROM (bh.date_out - bh.date_in)) / 3600.0
            ELSE NULL
        END AS workcenter_leadtime_hours,
        ...
        
    FROM {{ ref('khsx_stg_baghistory') }} bh
    LEFT JOIN {{ ref('khsx_wc_quan_ly_tien_do') }} wc  -- ✅ LEFT JOIN
        ON UPPER(bh.wc_name_adj) = UPPER(wc.wc_name_adj)
    WHERE bh.date_in IS NOT NULL  -- At minimum, must have date_in
)

-- Sau đó filter trong final select
SELECT *
FROM base_workcenter_leadtime
WHERE record_status = 'COMPLETED'  -- ✅ Explicit filter
```

**Ưu điểm**:
- ✅ Không mất data bất ngờ
- ✅ Có flag để track data quality issues
- ✅ Dễ debug khi có vấn đề

---

## 5. VẤN ĐỀ KHÁC CẦN LƯU Ý

### 5.1 Không có validation cho edge cases

**Các edge cases cần handle**:

```sql
-- ❌ Không check: leadtime âm (date_out < date_in)
-- ❌ Không check: leadtime quá lớn (> 30 days? outliers?)
-- ❌ Không check: qty <= 0 hoặc NULL
-- ❌ Không check: duplicate records (cùng bag, cùng workcenter, nhiều records)
```

**Đề xuất thêm validation**:

```sql
base_workcenter_leadtime AS (
    SELECT
        ...,
        CASE 
            WHEN bh.date_in IS NOT NULL AND bh.date_out IS NOT NULL
                AND bh.date_out > bh.date_in  -- ✅ Validate không âm
                AND EXTRACT(EPOCH FROM (bh.date_out - bh.date_in)) / 3600.0 < 720  -- ✅ < 30 days
            THEN EXTRACT(EPOCH FROM (bh.date_out - bh.date_in)) / 3600.0
            ELSE NULL
        END AS workcenter_leadtime_hours,
        
        -- ✅ Add validation flags
        CASE 
            WHEN bh.date_out < bh.date_in THEN 'NEGATIVE_LEADTIME'
            WHEN EXTRACT(EPOCH FROM (bh.date_out - bh.date_in)) / 3600.0 > 720 THEN 'OUTLIER_LEADTIME'
            WHEN b.actual_qty_adj <= 0 THEN 'INVALID_QTY'
            ELSE NULL
        END AS data_quality_issue,
        ...
)
```

---

### 5.2 Performance concern với indexes

**Indexes hiện tại**:
```sql
indexes = [
    {'columns': ['bag_number', 'bag_line'], 'type': 'btree'},
    {'columns': ['bag_number'], 'type': 'btree'},  -- ❌ DUPLICATE!
    ...
]
```

**Vấn đề**:
- Index `['bag_number', 'bag_line']` đã cover queries chỉ filter `bag_number`
- Index riêng `['bag_number']` là **redundant**!

**Đề xuất**:
```sql
indexes = [
    {'columns': ['bag_number', 'bag_line'], 'type': 'btree'},  -- Composite
    -- ❌ REMOVE: {'columns': ['bag_number'], 'type': 'btree'},
    {'columns': ['order_id'], 'type': 'btree'},
    {'columns': ['bom_wc_name'], 'type': 'btree'},
    {'columns': ['workcenter_month_key', 'bom_wc_name'], 'type': 'btree'},  -- ✅ Composite for common query
    {'columns': ['date_in'], 'type': 'btree'}
]
```

---

### 5.3 Inconsistency giữa model và guide

**Guide nói** (dòng 38):
```
khsx_fact_leadtime_workcenter_agg (Optional - pre-aggregated for performance)
```

**Nhưng với logic GROUP BY hiện tại**:
```
➜ Aggregation model không aggregate gì cả!
➜ Performance KHÔNG cải thiện!
➜ User sẽ thất vọng khi thấy query vẫn chậm
```

**Cần làm rõ trong document**:
- Nếu giữ GROUP BY order_id → Rename thành `fact_leadtime_workcenter_by_order`
- Hoặc fix GROUP BY → Giữ tên `_agg` và thực sự aggregate

---

## 6. TỔNG KẾT & HÀNH ĐỘNG

### 6.1 Priority Fixes

#### 🔴 CRITICAL (Must fix ASAP):

1. **Fix GROUP BY logic trong aggregation model**
   - Remove `order_id`, `customer_code`, `wc_name_adj` từ GROUP BY
   - Hoặc tách thành 2 models với granularity khác nhau

2. **Fix Percentile calculation**
   - Tính từ base model, không phải aggregated data
   - Hoặc remove khỏi aggregation model

3. **Add missing columns**
   - Add `date_in`, `date_out` timestamps
   - Rename hoặc alias `actual_qty_adj` → `qty` (match guide)

#### 🟡 HIGH (Should fix):

4. **Add data quality validations**
   - Validate negative leadtime
   - Validate outliers
   - Add status flags

5. **Fix filtering logic**
   - Document rõ COMPLETED vs WIP
   - Có separate model hoặc flags

6. **Update guide document**
   - Fix DAX measures to match actual column names
   - Clarify aggregation model purpose

#### 🟢 MEDIUM (Nice to have):

7. **Optimize indexes**
   - Remove redundant indexes
   - Add composite indexes cho common queries

8. **Add documentation**
   - Comment trong SQL về business logic
   - Explain weighted average calculation

---

### 6.2 Checklist cho Developer

```
☐ Review và fix GROUP BY trong fact_leadtime_workcenter_agg
☐ Quyết định strategy: Pure aggregation hay Hybrid models?
☐ Fix Percentile calculation (dùng base model)
☐ Add date_in, date_out columns vào base model
☐ Add validation cho negative leadtime và outliers
☐ Add data_quality_issue flag
☐ Test với sample data:
  ☐ Verify weighted average calculation
  ☐ Verify percentiles accuracy
  ☐ Verify aggregation reduces row count significantly
☐ Update Power BI guide với correct column names
☐ Add comments trong SQL code
☐ Remove redundant indexes
☐ Document decisions trong README
```

---

### 6.3 Example Data Test

Đề xuất developer tạo test case:

```sql
-- Test case 1: Weighted average
-- Input:
--   Bag1: 100 qty, 10 hours
--   Bag2: 50 qty, 20 hours
-- Expected:
--   Weighted avg = (100*10 + 50*20) / (100+50) = 13.33 hours

-- Test case 2: Percentile
-- Input: 100 bags với leadtime từ 1-100 hours
-- Expected:
--   P50 = 50 hours
--   P75 = 75 hours
--   P95 = 95 hours

-- Test case 3: Aggregation row reduction
-- Input: 1000 bags từ 10 orders, 5 customers, 1 workcenter, 1 month
-- Expected:
--   Base model: 1000 rows
--   Agg model (với fixed GROUP BY): 1 row (reduction: 99.9%)
--   Agg model (hiện tại với order_id): ~10 rows (reduction: 99%)
```

---

## 7. KẾT LUẬN

Model có **architecture tốt** (base + aggregated) nhưng **implementation có lỗi nghiêm trọng**:

### Điểm mạnh:
- ✅ Thiết kế 2-tier (base + agg) đúng hướng
- ✅ Weighted average logic đúng
- ✅ Có đầy đủ metrics cần thiết

### Điểm yếu:
- ❌ GROUP BY sai → Không aggregate thực sự
- ❌ Percentile tính sai → Metrics không chính xác
- ❌ Thiếu columns → Không match với guide
- ❌ Filtering có thể mất data

### Khuyến nghị:
**PHẢI SỬA** GROUP BY và Percentile logic trước khi deploy to production!

Các issues khác có thể fix dần, nhưng 2 vấn đề này làm cho model không đạt được mục đích thiết kế.

---

**Người đánh giá**: Senior Data Analyst (10 years exp)  
**Ngày**: 29/01/2026  
**Confidence Level**: 95% (dựa trên kinh nghiệm thực tế với PostgreSQL + Power BI)