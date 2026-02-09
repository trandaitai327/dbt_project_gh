# Sửa Logic Tính Toán: StockOUT là Số Âm

## 📋 Tóm tắt

Trong dữ liệu nguồn, `StockOUTQty`, `StockOUTWeight`, và `StockOUT24KWeight` **đã được lưu dưới dạng số âm** (ví dụ: -30 thay vì 30).

Do đó, công thức tính toán phải là:
- ✅ **Đúng**: `Begin + IN + OUT` (vì OUT đã là số âm)
- ❌ **Sai**: `Begin + IN - OUT` (sẽ thành cộng thêm 2 lần)

## 🔧 Các thay đổi đã thực hiện

### 1. `agg_inventory_period.sql`

**Trước (SAI)**:
```sql
period_ending_qty = begin + in - out
```

**Sau (ĐÚNG)**:
```sql
period_ending_qty = begin + in + out  -- Vì out đã là số âm
```

### 2. `fact_daily_stock.sql`

**Trước (SAI)**:
```sql
net_qty_change = stock_in_qty - stock_out_qty
qty_change_percent = (stock_in_qty - stock_out_qty) / begin_qty * 100
```

**Sau (ĐÚNG)**:
```sql
net_qty_change = stock_in_qty + stock_out_qty  -- Vì stock_out_qty đã là số âm
qty_change_percent = (stock_in_qty + stock_out_qty) / begin_qty * 100
```

### 3. `agg_inventory_item_analysis.sql`

**Đã đúng từ đầu**:
```sql
total_usage_qty = sum(stock_in_qty + stock_out_qty)  -- Đúng vì stock_out_qty đã là số âm
```

## 📊 Ví dụ minh họa

### Dữ liệu mẫu:
- BeginQty: 100
- StockINQty: 50
- StockOUTQty: **-30** (đã là số âm trong DB)

### Tính toán:

**Công thức đúng**:
```
EndingQty = Begin + IN + OUT
         = 100 + 50 + (-30)
         = 120 ✅
```

**Công thức sai (trước khi sửa)**:
```
EndingQty = Begin + IN - OUT
         = 100 + 50 - (-30)
         = 100 + 50 + 30
         = 180 ❌ (Sai 60!)
```

## ✅ Kết quả

Sau khi sửa:
- ✅ `period_ending_qty` trong `agg_inventory_period` sẽ đúng
- ✅ `net_qty_change` trong `fact_daily_stock` sẽ đúng
- ✅ Tất cả calculations sẽ phù hợp với stored procedure `sp_Insert_tblDailyStock`

## 🔍 Validation

Để kiểm tra sau khi deploy:

```sql
-- Kiểm tra trong agg_inventory_period
SELECT 
    period_begin_qty,
    period_stock_in_qty,
    period_stock_out_qty,
    period_ending_qty,
    period_begin_qty + period_stock_in_qty + period_stock_out_qty as calculated_ending,
    period_ending_qty - (period_begin_qty + period_stock_in_qty + period_stock_out_qty) as difference
FROM agg_inventory_period
WHERE abs(period_ending_qty - (period_begin_qty + period_stock_in_qty + period_stock_out_qty)) > 0.01
LIMIT 100;
```

Nếu không có records nào trả về, nghĩa là logic đã đúng! ✅

