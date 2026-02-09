# Phân tích Logic Tính StockIN và StockOUT trong sp_Insert_tblDailyStock

## 🔍 Phân tích CTE `bb` (StockIN/StockOUT)

### Code hiện tại (Dòng 42-50)

```sql
left join
(Select Convert(date, a.TransDate) as TransDate,  
        a.Warehouse, a.Location, a.ItemNo,
        Sum(isnull(a.StockINQty,0)) As StockINQty,
        Sum(isnull(a.StockINWeight,0)) As StockINWeight, 
        Sum(isnull(a.StockOUTQty, 0)) As StockOUTQty,
        Sum(isnull(a.StockOUTWeight,0)) As StockOUTWeight, 
        b.OnhandQty as OnhandQty, 
        b.OnhandWeight as OnhandWeight,
        Sum(isnull((a.StockINWeight*a.YearGold)/99.99,0)) As StockIN24KWeight,
        Sum(isnull((a.StockOUTWeight*a.YearGold)/99.99,0)) As StockOUT24KWeight,
        (b.OnhandWeight * Max(a.YearGold)) as Onhand24KWeight  
From sqlReport..tblTransStock As a 
left join Production..MITLOC As b  
    On a.facility =b.facility 
    And a.warehouse =b.warehouse 
    And a.Location =b.Location 
    And a.ItemNo =b.ItemNo    
Where a.Facility ='SIP' and a.Warehouse ='1031'
And Convert(date, a.TransDate) = @vDateTrans  -- @vDateTrans = hôm qua
Group by Convert(date, a.TransDate),
         a.ItemNo, a.Warehouse, a.Location,
         b.OnhandQty, b.OnhandWeight 
)bb on aa.TransDate = bb.TransDate 
   And aa.warehouse =bb.warehouse 
   and aa.Location =bb.location  
   And aa.ItemNo =bb.ItemNo
```

## 📊 Logic Tính Toán

### 1. Nguồn dữ liệu

**Bảng chính**: `sqlReport..tblTransStock`
- Chứa các giao dịch nhập/xuất kho
- Có các cột: `StockINQty`, `StockINWeight`, `StockOUTQty`, `StockOUTWeight`
- `TransDate`: Ngày giao dịch

**Bảng join**: `Production..MITLOC`
- Bảng tồn kho hiện tại (real-time)
- Cung cấp `OnhandQty`, `OnhandWeight` (tồn kho hiện tại)
- Cung cấp `YearGold` để tính 24K weight

### 2. Điều kiện Filter

```sql
Where a.Facility ='SIP' 
  and a.Warehouse ='1031'
  And Convert(date, a.TransDate) = @vDateTrans  -- @vDateTrans = hôm qua
```

**Lưu ý quan trọng**:
- ⚠️ `@vDateTrans = DateAdd(day,-1,getdate())` → **Hôm qua**
- ⚠️ Lấy giao dịch của **hôm qua**, không phải hôm nay!

### 3. Tính toán StockIN/StockOUT

**StockIN**:
```sql
Sum(isnull(a.StockINQty,0)) As StockINQty
Sum(isnull(a.StockINWeight,0)) As StockINWeight
Sum(isnull((a.StockINWeight*a.YearGold)/99.99,0)) As StockIN24KWeight
```

**StockOUT**:
```sql
Sum(isnull(a.StockOUTQty, 0)) As StockOUTQty
Sum(isnull(a.StockOUTWeight,0)) As StockOUTWeight
Sum(isnull((a.StockOUTWeight*a.YearGold)/99.99,0)) As StockOUT24KWeight
```

**Group By**:
```sql
Group by Convert(date, a.TransDate),
         a.ItemNo, a.Warehouse, a.Location,
         b.OnhandQty, b.OnhandWeight
```

### 4. Tính toán 24K Weight

**Công thức**:
```sql
StockIN24KWeight = (StockINWeight * YearGold) / 99.99
StockOUT24KWeight = (StockOUTWeight * YearGold) / 99.99
```

**Lưu ý**:
- `YearGold` lấy từ `tblTransStock` (có thể khác nhau giữa các giao dịch)
- Sử dụng `Max(a.YearGold)` cho `Onhand24KWeight` (có thể không chính xác nếu có nhiều YearGold khác nhau)

## ⚠️ Vấn đề phát hiện

### 1. **Timing Issue - Lấy giao dịch của hôm qua**

**Vấn đề**:
- `@vDateTrans = hôm qua`
- Lấy giao dịch của **hôm qua** để tính cho **hôm qua**
- Nhưng `TransDate` trong CTE `aa` có thể là **hôm qua** (từ `tblBeginStock`) hoặc **hôm qua** (từ `tblTransStock`)

**Kịch bản**:
```
Hôm qua (2/12): 
  - Có giao dịch trong tblTransStock: StockIN = 50, StockOUT = -30
  - sp_Insert_tblDailyStock chạy hôm nay (3/12)
  - Lấy giao dịch của 2/12 → Đúng ✅

Nhưng nếu:
  - sp_Insert_tblDailyStock chạy vào 2/12 (cho ngày 2/12)
  - Lấy giao dịch của 1/12 → Có thể thiếu giao dịch của 2/12 ❌
```

### 2. **Group By có thể tạo duplicate**

**Vấn đề**:
```sql
Group by Convert(date, a.TransDate),
         a.ItemNo, a.Warehouse, a.Location,
         b.OnhandQty, b.OnhandWeight  -- ⚠️ OnhandQty/Weight từ MITLOC
```

**Vấn đề**:
- `b.OnhandQty` và `b.OnhandWeight` từ `MITLOC` (tồn kho hiện tại)
- Nếu cùng một item/warehouse/location có nhiều giao dịch với `OnhandQty` khác nhau (do MITLOC được update giữa các giao dịch)
- → Sẽ tạo ra nhiều groups, dẫn đến duplicate hoặc tính sai

**Ví dụ**:
```
Item A, Warehouse 1031, Location L1:
- Giao dịch 1 (8:00): StockIN = 10, MITLOC.OnhandQty = 100
- Giao dịch 2 (10:00): StockOUT = -5, MITLOC.OnhandQty = 110 (đã update)
- Giao dịch 3 (14:00): StockIN = 20, MITLOC.OnhandQty = 105 (đã update)

→ Group by sẽ tạo 3 groups:
  - Group 1: StockIN = 10, OnhandQty = 100
  - Group 2: StockOUT = -5, OnhandQty = 110
  - Group 3: StockIN = 20, OnhandQty = 105

→ Khi JOIN với CTE aa, có thể tạo ra 3 records thay vì 1 record tổng hợp ❌
```

### 3. **YearGold có thể khác nhau**

**Vấn đề**:
```sql
(b.OnhandWeight * Max(a.YearGold)) as Onhand24KWeight
```

- Sử dụng `Max(a.YearGold)` - lấy giá trị lớn nhất
- Nhưng nếu các giao dịch có `YearGold` khác nhau, có thể không chính xác
- Nên dùng `YearGold` từ `MITLOC` hoặc tính trung bình có trọng số

### 4. **LEFT JOIN với MITLOC**

**Vấn đề**:
- LEFT JOIN với `MITLOC` để lấy `OnhandQty`, `OnhandWeight`
- Nhưng `OnhandQty` trong `MITLOC` là tồn kho **hiện tại** (real-time)
- Không phải tồn kho tại thời điểm giao dịch
- → Có thể không chính xác nếu có nhiều giao dịch trong ngày

## 🔧 Giải pháp đề xuất

### Solution 1: Sửa Group By - Loại bỏ OnhandQty/Weight

**Vấn đề**: Group by `OnhandQty` và `OnhandWeight` có thể tạo duplicate

**Giải pháp**:
```sql
Select Convert(date, a.TransDate) as TransDate,  
       a.Warehouse, a.Location, a.ItemNo,
       Sum(isnull(a.StockINQty,0)) As StockINQty,
       Sum(isnull(a.StockINWeight,0)) As StockINWeight, 
       Sum(isnull(a.StockOUTQty, 0)) As StockOUTQty,
       Sum(isnull(a.StockOUTWeight,0)) As StockOUTWeight, 
       -- Lấy OnhandQty từ record cuối cùng (hoặc MAX)
       Max(b.OnhandQty) as OnhandQty, 
       Max(b.OnhandWeight) as OnhandWeight,
       Sum(isnull((a.StockINWeight*a.YearGold)/99.99,0)) As StockIN24KWeight,
       Sum(isnull((a.StockOUTWeight*a.YearGold)/99.99,0)) As StockOUT24KWeight,
       (Max(b.OnhandWeight) * Max(a.YearGold)) as Onhand24KWeight  
From sqlReport..tblTransStock As a 
left join Production..MITLOC As b  
    On a.facility =b.facility 
    And a.warehouse =b.warehouse 
    And a.Location =b.Location 
    And a.ItemNo =b.ItemNo    
Where a.Facility ='SIP' and a.Warehouse ='1031'
And Convert(date, a.TransDate) = @vDateTrans
Group by Convert(date, a.TransDate),
         a.ItemNo, a.Warehouse, a.Location
         -- ⚠️ Loại bỏ b.OnhandQty, b.OnhandWeight khỏi GROUP BY
```

### Solution 2: Sửa tính toán 24K Weight

**Vấn đề**: Sử dụng `Max(YearGold)` có thể không chính xác

**Giải pháp**:
```sql
-- Tính trung bình có trọng số
Sum(isnull((a.StockINWeight*a.YearGold)/99.99,0)) As StockIN24KWeight,
Sum(isnull((a.StockOUTWeight*a.YearGold)/99.99,0)) As StockOUT24KWeight,
-- Onhand24KWeight: Lấy từ MITLOC nếu có YearGold
COALESCE(
    (b.OnhandWeight * b.YearGold / 99.99),
    (b.OnhandWeight * Max(a.YearGold) / 99.99)
) as Onhand24KWeight
```

### Solution 3: Đảm bảo lấy đúng ngày

**Vấn đề**: `@vDateTrans = hôm qua` có thể không đúng nếu chạy vào đầu ngày

**Giải pháp**:
```sql
-- Đảm bảo lấy giao dịch của đúng ngày
Declare @vDateTrans as date
Set @vDateTrans = CONVERT(date, DATEADD(day, -1, GETDATE()))

-- Trong query
And Convert(date, a.TransDate) = @vDateTrans
```

## 📊 Query để kiểm tra

### Query 1: Kiểm tra duplicate do Group By

```sql
-- Kiểm tra xem có duplicate records không
SELECT 
    Convert(date, a.TransDate) as TransDate,
    a.ItemNo, a.Warehouse, a.Location,
    b.OnhandQty,
    COUNT(*) as transaction_count,
    SUM(a.StockINQty) as total_stock_in,
    SUM(a.StockOUTQty) as total_stock_out
FROM sqlReport..tblTransStock a
LEFT JOIN Production..MITLOC b
    ON a.facility = b.facility 
    AND a.warehouse = b.warehouse 
    AND a.Location = b.Location 
    AND a.ItemNo = b.ItemNo
WHERE a.Facility = 'SIP' 
    AND a.Warehouse = '1031'
    AND Convert(date, a.TransDate) = CONVERT(date, DATEADD(day, -1, GETDATE()))
GROUP BY Convert(date, a.TransDate),
         a.ItemNo, a.Warehouse, a.Location,
         b.OnhandQty
HAVING COUNT(*) > 1  -- Tìm các trường hợp có nhiều groups
ORDER BY COUNT(*) DESC;
```

### Query 2: So sánh với dữ liệu thực tế

```sql
-- So sánh StockIN/StockOUT tính toán vs dữ liệu trong tblDailyStock
SELECT 
    ds.TransDate,
    ds.warehouse,
    ds.Location,
    ds.ItemNo,
    ds.StockINQty as daily_stock_in,
    ds.StockOUTQty as daily_stock_out,
    calc.total_stock_in as calculated_stock_in,
    calc.total_stock_out as calculated_stock_out,
    ds.StockINQty - calc.total_stock_in as diff_in,
    ds.StockOUTQty - calc.total_stock_out as diff_out
FROM tblDailyStock ds
LEFT JOIN (
    SELECT 
        Convert(date, a.TransDate) as TransDate,
        a.ItemNo, a.Warehouse, a.Location,
        SUM(a.StockINQty) as total_stock_in,
        SUM(a.StockOUTQty) as total_stock_out
    FROM sqlReport..tblTransStock a
    WHERE a.Facility = 'SIP' 
        AND a.Warehouse = '1031'
    GROUP BY Convert(date, a.TransDate),
             a.ItemNo, a.Warehouse, a.Location
) calc
    ON ds.TransDate = calc.TransDate
    AND ds.warehouse = calc.Warehouse
    AND ds.Location = calc.Location
    AND ds.ItemNo = calc.ItemNo
WHERE ds.TransDate >= DATEADD(day, -7, GETDATE())
    AND (abs(ds.StockINQty - COALESCE(calc.total_stock_in, 0)) > 0.01
         OR abs(ds.StockOUTQty - COALESCE(calc.total_stock_out, 0)) > 0.01)
ORDER BY abs(ds.StockINQty - COALESCE(calc.total_stock_in, 0)) DESC;
```

### Query 3: Kiểm tra YearGold

```sql
-- Kiểm tra xem có nhiều YearGold khác nhau không
SELECT 
    Convert(date, a.TransDate) as TransDate,
    a.ItemNo, a.Warehouse, a.Location,
    COUNT(DISTINCT a.YearGold) as distinct_yeargold_count,
    MIN(a.YearGold) as min_yeargold,
    MAX(a.YearGold) as max_yeargold,
    AVG(a.YearGold) as avg_yeargold
FROM sqlReport..tblTransStock a
WHERE a.Facility = 'SIP' 
    AND a.Warehouse = '1031'
    AND Convert(date, a.TransDate) >= DATEADD(day, -7, GETDATE())
GROUP BY Convert(date, a.TransDate),
         a.ItemNo, a.Warehouse, a.Location
HAVING COUNT(DISTINCT a.YearGold) > 1  -- Tìm các trường hợp có nhiều YearGold
ORDER BY COUNT(DISTINCT a.YearGold) DESC;
```

## 📝 Tóm tắt

### Logic hiện tại:
1. ✅ Lấy giao dịch từ `tblTransStock` của **hôm qua**
2. ✅ SUM `StockINQty` và `StockOUTQty` theo Item/Warehouse/Location
3. ⚠️ Group by bao gồm `OnhandQty` và `OnhandWeight` → Có thể tạo duplicate
4. ⚠️ Tính 24K weight bằng `YearGold` từ `tblTransStock`
5. ⚠️ Sử dụng `Max(YearGold)` cho `Onhand24KWeight` → Có thể không chính xác

### Vấn đề chính:
1. **Group By với OnhandQty/Weight** → Có thể tạo duplicate records
2. **YearGold calculation** → Sử dụng Max có thể không chính xác
3. **Timing** → Đảm bảo lấy đúng ngày giao dịch

### Khuyến nghị:
1. ✅ Loại bỏ `OnhandQty` và `OnhandWeight` khỏi GROUP BY
2. ✅ Sử dụng `Max()` hoặc `AVG()` cho các giá trị từ MITLOC
3. ✅ Cải thiện tính toán 24K weight
4. ✅ Chạy validation queries để kiểm tra

