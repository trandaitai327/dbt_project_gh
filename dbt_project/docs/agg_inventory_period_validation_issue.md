# Vấn đề: Tồn cuối kỳ không bằng Tồn đầu + Nhập - Xuất

## 🔍 Nguyên nhân có thể xảy ra

### 1. **Vấn đề với FULL OUTER JOIN và Missing Data**

**Vấn đề**:
- Khi một item có tồn đầu kỳ nhưng **không có nhập/xuất** trong kỳ → `period_movements` không có record
- Khi một item có nhập/xuất nhưng **không có tồn đầu kỳ** (item mới trong kỳ) → `beginning_period_filtered` không có record
- Khi một item có tồn cuối nhưng **không có tồn đầu và nhập/xuất** → Cả 3 CTE đều có thể thiếu

**Ví dụ**:
```
Item A:
- Có tồn đầu kỳ: 100
- Không có nhập/xuất trong kỳ (item không được sử dụng)
- Có tồn cuối kỳ: 100

→ FULL OUTER JOIN có thể tạo ra:
  - beginning_period_filtered: Item A, begin = 100
  - period_movements: NULL (không có record)
  - ending_period_filtered: Item A, end = 100
  
→ Kết quả: begin = 100, in = 0, out = 0, end = 100 ✅ ĐÚNG
```

Nhưng nếu:
```
Item B:
- Không có tồn đầu kỳ (item mới)
- Có nhập: 50
- Có tồn cuối: 50

→ FULL OUTER JOIN:
  - beginning_period_filtered: NULL
  - period_movements: Item B, in = 50
  - ending_period_filtered: Item B, end = 50
  
→ Kết quả: begin = 0, in = 50, out = 0, end = 50 ✅ ĐÚNG
```

### 2. **Vấn đề với Multiple Items/Warehouses/Locations**

**Vấn đề**: Khi aggregate nhiều items/warehouses/locations, có thể có:
- Items khác nhau có cùng kỳ
- Một item ở nhiều warehouses/locations
- Logic JOIN có thể tạo ra combination sai

**Ví dụ**:
```
Item A, Warehouse 1:
- Begin: 100
- In: 50
- Out: 30
- End: 120

Item A, Warehouse 2:
- Begin: 200
- In: 100
- Out: 50
- End: 250

→ Nếu aggregate không đúng:
  - Begin: 100 (chỉ lấy Warehouse 1)
  - In: 150 (tổng cả 2 warehouses)
  - Out: 80 (tổng cả 2 warehouses)
  - End: 250 (chỉ lấy Warehouse 2)
  
→ 100 + 150 - 80 = 170 ≠ 250 ❌ SAI
```

### 3. **Vấn đề với Dữ liệu Gốc (fact_daily_stock)**

**Vấn đề**: Nếu trong `fact_daily_stock`, công thức `ending = begin + in - out` không đúng ở một số records, thì khi aggregate sẽ bị sai.

**Kiểm tra**:
```sql
-- Kiểm tra dữ liệu không đúng
SELECT 
    trans_date,
    warehouse_code,
    location_code,
    item_no,
    begin_qty,
    stock_in_qty,
    stock_out_qty,
    ending_qty,
    (begin_qty + stock_in_qty - stock_out_qty) as calculated_ending,
    ending_qty - (begin_qty + stock_in_qty - stock_out_qty) as difference
FROM fact_daily_stock
WHERE ending_qty != (begin_qty + stock_in_qty - stock_out_qty)
LIMIT 100;
```

### 4. **Vấn đề với Date Dimension Join**

**Vấn đề**: Nếu `trans_date` không match với `dim_date.date`, thì:
- `daily_with_date_dim` sẽ có NULL cho các date fields
- Partition trong window function sẽ không đúng
- Có thể tạo ra nhiều records cho cùng một kỳ

### 5. **Vấn đề với Multiple Periods trong cùng Kỳ**

**Vấn đề**: Nếu một item có nhiều records trong cùng một kỳ (ví dụ: nhiều ngày), và logic partition không đúng, có thể:
- Lấy tồn đầu của ngày không phải ngày đầu tiên
- Lấy tồn cuối của ngày không phải ngày cuối cùng

## 🔧 Giải pháp

### Solution 1: Đảm bảo Logic JOIN đúng

Sửa model để đảm bảo mỗi combination chỉ có 1 record:

```sql
-- Thay vì FULL OUTER JOIN, sử dụng UNION ALL và aggregate
with all_periods as (
    select distinct
        year_number,
        quarter_number,
        month_number,
        month_name_vi,
        week_of_year,
        week_range,
        warehouse_code,
        location_code,
        item_no
    from daily_with_date_dim
)
```

### Solution 2: Validate dữ liệu gốc

Thêm validation trong `fact_daily_stock`:

```sql
-- Thêm check constraint hoặc test
{{ config(
    tests=[
        "dbt_utils.expression_is_true",
        {
            "expression": "ending_qty = begin_qty + stock_in_qty - stock_out_qty",
            "config": {"severity": "error"}
        }
    ]
) }}
```

### Solution 3: Sử dụng calculated_ending thay vì period_ending

Thay vì lấy `period_ending_qty` từ `ending_period_filtered`, tính toán từ công thức:

```sql
-- Thay vì:
coalesce(e.period_ending_qty, 0) as period_ending_qty

-- Sử dụng:
coalesce(b.period_begin_qty, 0) + 
coalesce(p.period_stock_in_qty, 0) - 
coalesce(p.period_stock_out_qty, 0) as period_ending_qty
```

### Solution 4: Thêm Validation Column

Thêm column để kiểm tra sự khác biệt:

```sql
-- Thêm vào SELECT
case 
    when abs(
        coalesce(e.period_ending_qty, 0) - 
        (coalesce(b.period_begin_qty, 0) + 
         coalesce(p.period_stock_in_qty, 0) - 
         coalesce(p.period_stock_out_qty, 0))
    ) > 0.01  -- Cho phép sai số làm tròn
    then 1 
    else 0 
end as has_validation_error
```

## 🎯 Khuyến nghị

### Ngắn hạn
1. ✅ **Kiểm tra dữ liệu gốc**: Verify `fact_daily_stock` có đúng công thức không
2. ✅ **Thêm validation column**: Để identify records có vấn đề
3. ✅ **Review logic JOIN**: Đảm bảo mỗi combination chỉ có 1 record

### Dài hạn
1. ✅ **Refactor model**: Sử dụng calculated ending thay vì lấy từ ending_period
2. ✅ **Add data tests**: Test validation trong dbt
3. ✅ **Document business rules**: Rõ ràng về cách tính tồn đầu/cuối kỳ

## 📝 Query để Debug

```sql
-- Tìm các records có vấn đề
SELECT 
    year_number,
    quarter_number,
    month_number,
    warehouse_code,
    location_code,
    item_no,
    period_begin_qty,
    period_stock_in_qty,
    period_stock_out_qty,
    period_ending_qty,
    calculated_ending_qty,
    period_ending_qty - calculated_ending_qty as difference
FROM agg_inventory_period
WHERE abs(period_ending_qty - calculated_ending_qty) > 0.01
ORDER BY abs(period_ending_qty - calculated_ending_qty) DESC
LIMIT 100;
```

