# Phân tích Sự Khác Biệt về Warehouse Filter

## 🔍 So sánh Warehouse Filter

### 1. sp_Insert_tblBeginStock

**Dòng 23**:
```sql
Where a.Facility ='SIP' 
  and a.Warehouse in ('103','1031','1032','1033','106','108','112','1036','1037')
```

**Kho được xử lý**: 9 kho
- '103', '1031', '1032', '1033', '106', '108', '112', '1036', '1037'

### 2. sp_Insert_tblDailyStock

**Dòng 35, 39, 48, 54**:
```sql
where a.Facility ='SIP' and Warehouse ='1031'  -- Chỉ kho 1031
```

**Kho được xử lý**: Chỉ 1 kho
- '1031'

## ⚠️ Vấn đề phát hiện

### 1. **Inconsistency - Không nhất quán**

**Vấn đề**:
- `tblBeginStock` có dữ liệu từ **9 kho**
- `tblDailyStock` chỉ có dữ liệu từ **1 kho** (1031)
- → Dẫn đến mismatch khi JOIN

**Kịch bản**:
```
Kho 1032:
- Có dữ liệu trong tblBeginStock (từ sp_Insert_tblBeginStock)
- KHÔNG có dữ liệu trong tblDailyStock (vì sp_Insert_tblDailyStock chỉ xử lý 1031)
- → Khi JOIN, sẽ không match được
- → BeginQty sẽ là NULL cho kho 1032
```

### 2. **Missing Data - Thiếu dữ liệu**

**Vấn đề**:
- Các kho khác (103, 1032, 1033, 106, 108, 112, 1036, 1037) không có dữ liệu trong `tblDailyStock`
- → Không thể theo dõi tồn kho hàng ngày cho các kho này
- → Báo cáo sẽ thiếu dữ liệu

### 3. **Logic JOIN sẽ fail**

**Vấn đề trong sp_Insert_tblDailyStock**:

**CTE `aa`** (Dòng 31-41):
```sql
-- Union của 2 nguồn:
-- 1. tblBeginStock: Chỉ lấy Warehouse = '1031' (dòng 35)
-- 2. tblTransStock: Chỉ lấy Warehouse = '1031' (dòng 39)
```

**CTE `cc`** (Dòng 51-55):
```sql
-- Lấy BeginQty từ tblBeginStock: Chỉ lấy Warehouse = '1031' (dòng 54)
```

**Nhưng**:
- `tblBeginStock` có dữ liệu từ **9 kho** (từ sp_Insert_tblBeginStock)
- `sp_Insert_tblDailyStock` chỉ tìm trong `tblBeginStock` với `Warehouse = '1031'`
- → Logic này đúng, nhưng chỉ xử lý được 1 kho

## 🔍 Phân tích sâu hơn

### Tại sao có sự khác biệt?

#### Giả thuyết 1: Chỉ kho 1031 cần báo cáo hàng ngày

**Có thể**:
- Chỉ kho 1031 cần báo cáo tồn kho hàng ngày
- Các kho khác chỉ cần báo cáo tồn đầu tháng (từ tblBeginStock)

**Nhưng**:
- ⚠️ Nếu vậy, tại sao `tblBeginStock` lại có dữ liệu từ 9 kho?
- ⚠️ Logic không nhất quán

#### Giả thuyết 2: sp_Insert_tblDailyStock chưa được update

**Có thể**:
- Ban đầu chỉ có kho 1031
- Sau đó thêm các kho khác vào `sp_Insert_tblBeginStock`
- Nhưng `sp_Insert_tblDailyStock` chưa được update

**Nhưng**:
- ⚠️ Cần xác nhận với business

#### Giả thuyết 3: Có nhiều stored procedures cho các kho khác

**Có thể**:
- Có các stored procedures riêng cho từng kho
- Hoặc có parameter để chọn kho

**Nhưng**:
- ⚠️ Cần kiểm tra codebase

## 🔧 Giải pháp đề xuất

### Solution 1: Đồng bộ Warehouse Filter

**Sửa `sp_Insert_tblDailyStock` để xử lý tất cả các kho**:

```sql
-- Thay đổi tất cả các chỗ filter Warehouse
Where a.Facility ='SIP' 
  and a.Warehouse in ('103','1031','1032','1033','106','108','112','1036','1037')
```

**Thay đổi cần thiết**:
1. **CTE `aa` - Dòng 35**: Thay `Warehouse ='1031'` → `Warehouse in (...)`
2. **CTE `aa` - Dòng 39**: Thay `Warehouse ='1031'` → `Warehouse in (...)`
3. **CTE `bb` - Dòng 48**: Thay `a.Warehouse ='1031'` → `a.Warehouse in (...)`
4. **CTE `cc` - Dòng 54**: Thay `a.Warehouse ='1031'` → `a.Warehouse in (...)`

**Ưu điểm**:
- ✅ Nhất quán với `sp_Insert_tblBeginStock`
- ✅ Xử lý được tất cả các kho
- ✅ Đầy đủ dữ liệu cho báo cáo

**Nhược điểm**:
- ⚠️ Có thể tăng thời gian chạy
- ⚠️ Cần test kỹ với tất cả các kho

### Solution 2: Tạo Parameter cho Warehouse

**Thêm parameter vào stored procedure**:

```sql
ALTER PROCEDURE [dbo].[sp_Insert_tblDailyStock]
    @WarehouseList VARCHAR(MAX) = '1031'  -- Default là 1031
AS
BEGIN
    -- Sử dụng dynamic SQL hoặc table variable
    -- ...
END
```

**Ưu điểm**:
- ✅ Linh hoạt, có thể chọn kho cần xử lý
- ✅ Có thể chạy cho từng kho riêng

**Nhược điểm**:
- ⚠️ Phức tạp hơn
- ⚠️ Cần thay đổi cách gọi stored procedure

### Solution 3: Tạo Stored Procedure riêng cho từng kho

**Tạo `sp_Insert_tblDailyStock_AllWarehouses`**:

```sql
-- Xử lý tất cả các kho
-- Logic tương tự nhưng filter cho tất cả kho
```

**Ưu điểm**:
- ✅ Giữ nguyên stored procedure cũ
- ✅ Có thể chạy song song

**Nhược điểm**:
- ⚠️ Code duplication
- ⚠️ Khó maintain

## 📊 Query để kiểm tra

### Query 1: Kiểm tra dữ liệu trong tblBeginStock vs tblDailyStock

```sql
-- So sánh số lượng kho trong 2 bảng
SELECT 
    'tblBeginStock' as table_name,
    COUNT(DISTINCT Warehouse) as warehouse_count,
    STRING_AGG(DISTINCT Warehouse, ', ') as warehouses
FROM sqlReport..tblBeginStock
WHERE Facility = 'SIP'
    AND InputDate >= DATEADD(day, -7, GETDATE())

UNION ALL

SELECT 
    'tblDailyStock' as table_name,
    COUNT(DISTINCT warehouse) as warehouse_count,
    STRING_AGG(DISTINCT warehouse, ', ') as warehouses
FROM tblDailyStock
WHERE TransDate >= DATEADD(day, -7, GETDATE());
```

### Query 2: Kiểm tra kho nào có dữ liệu trong tblBeginStock nhưng không có trong tblDailyStock

```sql
-- Kho có trong tblBeginStock nhưng không có trong tblDailyStock
SELECT DISTINCT
    bs.Warehouse,
    COUNT(DISTINCT bs.ItemNo) as item_count_in_begin,
    COUNT(DISTINCT ds.ItemNo) as item_count_in_daily
FROM sqlReport..tblBeginStock bs
LEFT JOIN tblDailyStock ds
    ON bs.Warehouse = ds.warehouse
    AND bs.ItemNo = ds.ItemNo
    AND ds.TransDate >= DATEADD(day, -7, GETDATE())
WHERE bs.Facility = 'SIP'
    AND bs.InputDate >= DATEADD(day, -7, GETDATE())
GROUP BY bs.Warehouse
HAVING COUNT(DISTINCT ds.ItemNo) = 0  -- Không có trong tblDailyStock
ORDER BY bs.Warehouse;
```

### Query 3: Kiểm tra giao dịch trong tblTransStock

```sql
-- Kiểm tra xem các kho khác có giao dịch không
SELECT 
    Warehouse,
    COUNT(*) as transaction_count,
    COUNT(DISTINCT ItemNo) as item_count,
    MIN(TransDate) as first_transaction,
    MAX(TransDate) as last_transaction
FROM sqlReport..tblTransStock
WHERE Facility = 'SIP'
    AND Warehouse IN ('103','1031','1032','1033','106','108','112','1036','1037')
    AND TransDate >= DATEADD(day, -30, GETDATE())
GROUP BY Warehouse
ORDER BY Warehouse;
```

## 📝 Khuyến nghị

### Ngắn hạn
1. ✅ **Chạy validation queries** để xác định:
   - Kho nào có dữ liệu trong `tblBeginStock` nhưng không có trong `tblDailyStock`
   - Kho nào có giao dịch trong `tblTransStock`
   - Scope của vấn đề

2. ✅ **Xác nhận với business**:
   - Có cần báo cáo hàng ngày cho tất cả các kho không?
   - Hay chỉ kho 1031?

### Dài hạn
1. ✅ **Implement Solution 1** (đồng bộ warehouse filter) nếu cần xử lý tất cả kho
2. ✅ **Hoặc Solution 2** (parameter) nếu cần linh hoạt
3. ✅ **Document rõ ràng** logic và business rules
4. ✅ **Add validation** để đảm bảo consistency

## 🎯 Kết luận

**Vấn đề chính**:
- ⚠️ `sp_Insert_tblBeginStock` xử lý **9 kho**
- ⚠️ `sp_Insert_tblDailyStock` chỉ xử lý **1 kho** (1031)
- ⚠️ Dẫn đến **inconsistency** và **missing data**

**Cần quyết định**:
1. Có cần báo cáo hàng ngày cho tất cả các kho không?
2. Nếu có → Sửa `sp_Insert_tblDailyStock` để xử lý tất cả kho
3. Nếu không → Cần document rõ ràng business rule

