# Phân tích Logic Tính BeginQty trong sp_Insert_tblDailyStock

## 🔍 Phân tích Stored Procedure

### Logic hiện tại

**Dòng 52-55**: CTE `cc` (beginning stock)
```sql
select Convert(date, DateAdd(day,-1,a.InputDate)) as TransDate,
       a.Warehouse, a.Location, ItemNo,
       a.OnhandQty as BeginQty,
       a.OnhandWeight as BeginWeight,
       (a.OnhandWeight*a.YearGold/99.99) as Begin24KWeight 
from sqlReport..tblBeginStock As a  
where a.Facility ='SIP' and a.Warehouse ='1031' 
And Convert(varchar(8), a.InputDate, 112) = @vDateEndding
```

**Giải thích**:
- `@vDateEndding = convert(varchar(8),getdate(),112)` → Ngày hôm nay (YYYYMMDD)
- Lấy dữ liệu từ `tblBeginStock` có `InputDate = hôm nay`
- `TransDate = DateAdd(day,-1, InputDate)` → Ngày hôm qua
- `BeginQty = a.OnhandQty` từ `tblBeginStock`

### Vấn đề phát hiện

**BeginQty hôm nay KHÔNG bằng EndingQty hôm qua** vì:

1. **Nguồn dữ liệu khác nhau**:
   - `BeginQty` lấy từ `tblBeginStock` (bảng tồn đầu ngày)
   - `EndingQty` lấy từ `tblDailyStock` (bảng tồn cuối ngày)
   - Hai bảng này có thể không đồng bộ

2. **Logic không liên kết**:
   - Stored procedure không có logic để đảm bảo `BeginQty hôm nay = EndingQty hôm qua`
   - Chỉ lấy `BeginQty` từ `tblBeginStock` mà không kiểm tra với `tblDailyStock` của ngày trước

3. **Có thể có nhiều records**:
   - Nếu `tblBeginStock` có nhiều records cho cùng `ItemNo/Warehouse/Location` với `InputDate = hôm nay`
   - LEFT JOIN có thể không match đúng hoặc tạo duplicate

## 🔧 Nguyên nhân có thể

### 1. tblBeginStock không được update đúng

**Kịch bản**:
- `tblBeginStock` được update từ một process khác
- Process này có thể không đồng bộ với `tblDailyStock`
- Hoặc có delay trong việc update

### 2. Logic tính BeginQty không đúng

**Kịch bản**:
- `tblBeginStock.OnhandQty` có thể được tính từ một nguồn khác
- Không phải từ `tblDailyStock.EndingQty` của ngày trước

### 3. Missing data hoặc data quality issues

**Kịch bản**:
- Một số items có trong `tblDailyStock` nhưng không có trong `tblBeginStock`
- Hoặc ngược lại
- Dẫn đến mismatch

## 🔍 Query để kiểm tra

### Query 1: So sánh BeginQty hôm nay vs EndingQty hôm qua

```sql
-- So sánh BeginQty hôm nay với EndingQty hôm qua
SELECT 
    today.TransDate as today_date,
    today.warehouse,
    today.Location,
    today.ItemNo,
    today.BeginQty as begin_qty_today,
    yesterday.EndingQty as ending_qty_yesterday,
    today.BeginQty - yesterday.EndingQty as difference,
    CASE 
        WHEN abs(today.BeginQty - yesterday.EndingQty) > 0.01 
        THEN 'MISMATCH' 
        ELSE 'OK' 
    END as status
FROM tblDailyStock today
LEFT JOIN tblDailyStock yesterday
    ON today.warehouse = yesterday.warehouse
    AND today.Location = yesterday.Location
    AND today.ItemNo = yesterday.ItemNo
    AND yesterday.TransDate = DATEADD(day, -1, today.TransDate)
WHERE today.TransDate = CONVERT(date, GETDATE())
    AND (today.BeginQty != yesterday.EndingQty 
         OR yesterday.EndingQty IS NULL)
ORDER BY abs(today.BeginQty - COALESCE(yesterday.EndingQty, 0)) DESC;
```

### Query 2: Kiểm tra tblBeginStock vs tblDailyStock

```sql
-- So sánh tblBeginStock với EndingQty của ngày trước
SELECT 
    bs.InputDate,
    bs.Warehouse,
    bs.Location,
    bs.ItemNo,
    bs.OnhandQty as begin_stock_qty,
    ds.EndingQty as daily_stock_ending_qty,
    bs.OnhandQty - ds.EndingQty as difference
FROM sqlReport..tblBeginStock bs
LEFT JOIN tblDailyStock ds
    ON bs.Warehouse = ds.warehouse
    AND bs.Location = ds.Location
    AND bs.ItemNo = ds.ItemNo
    AND ds.TransDate = CONVERT(date, DATEADD(day, -1, bs.InputDate))
WHERE bs.Facility = 'SIP' 
    AND bs.Warehouse = '1031'
    AND CONVERT(varchar(8), bs.InputDate, 112) = CONVERT(varchar(8), GETDATE(), 112)
    AND (bs.OnhandQty != ds.EndingQty OR ds.EndingQty IS NULL)
ORDER BY abs(bs.OnhandQty - COALESCE(ds.EndingQty, 0)) DESC;
```

### Query 3: Kiểm tra items missing

```sql
-- Items có trong tblDailyStock hôm qua nhưng không có BeginQty hôm nay
SELECT 
    ds.warehouse,
    ds.Location,
    ds.ItemNo,
    ds.EndingQty as yesterday_ending,
    bs.OnhandQty as today_begin
FROM tblDailyStock ds
LEFT JOIN sqlReport..tblBeginStock bs
    ON ds.warehouse = bs.Warehouse
    AND ds.Location = bs.Location
    AND ds.ItemNo = bs.ItemNo
    AND CONVERT(varchar(8), bs.InputDate, 112) = CONVERT(varchar(8), GETDATE(), 112)
WHERE ds.TransDate = CONVERT(date, DATEADD(day, -1, GETDATE()))
    AND bs.ItemNo IS NULL
ORDER BY ds.EndingQty DESC;
```

## 🔧 Giải pháp đề xuất

### Solution 1: Sửa Stored Procedure để dùng EndingQty hôm qua

**Thay đổi logic trong CTE `cc`**:

```sql
-- Thay vì lấy từ tblBeginStock, lấy từ tblDailyStock của ngày trước
left join 
(select Convert(date, a.TransDate) as TransDate,
        a.warehouse, a.Location, a.ItemNo,
        a.EndingQty as BeginQty,
        a.EndingWeight as BeginWeight,
        a.Ending24KWeight as Begin24KWeight 
 from tblDailyStock As a  
 where a.TransDate = CONVERT(date, DATEADD(day, -1, @vDateEndding))
)cc on aa.TransDate = cc.TransDate 
   And aa.warehouse = cc.warehouse 
   and aa.Location = cc.location  
   And aa.itemNo = cc.ItemNo
```

**Ưu điểm**:
- ✅ Đảm bảo `BeginQty hôm nay = EndingQty hôm qua`
- ✅ Logic rõ ràng, dễ hiểu
- ✅ Không phụ thuộc vào `tblBeginStock`

**Nhược điểm**:
- ⚠️ Cần đảm bảo `tblDailyStock` của ngày trước đã có dữ liệu
- ⚠️ Nếu ngày trước không có dữ liệu, sẽ bị NULL

### Solution 2: Hybrid - Ưu tiên EndingQty, fallback về tblBeginStock

```sql
left join 
(select Convert(date, COALESCE(ds.TransDate, DATEADD(day,-1,bs.InputDate))) as TransDate,
        COALESCE(ds.warehouse, bs.Warehouse) as warehouse,
        COALESCE(ds.Location, bs.Location) as Location,
        COALESCE(ds.ItemNo, bs.ItemNo) as ItemNo,
        COALESCE(ds.EndingQty, bs.OnhandQty) as BeginQty,
        COALESCE(ds.EndingWeight, bs.OnhandWeight) as BeginWeight,
        COALESCE(ds.Ending24KWeight, bs.OnhandWeight*bs.YearGold/99.99) as Begin24KWeight
 from sqlReport..tblBeginStock bs
 left join tblDailyStock ds
     on bs.Warehouse = ds.warehouse
     and bs.Location = ds.Location
     and bs.ItemNo = ds.ItemNo
     and ds.TransDate = CONVERT(date, DATEADD(day, -1, bs.InputDate))
 where bs.Facility ='SIP' and bs.Warehouse ='1031' 
   And Convert(varchar(8), bs.InputDate, 112) = @vDateEndding
)cc on aa.TransDate = cc.TransDate 
   And aa.warehouse = cc.warehouse 
   and aa.Location = cc.location  
   And aa.itemNo = cc.ItemNo
```

**Ưu điểm**:
- ✅ Ưu tiên dùng `EndingQty` từ `tblDailyStock` (đảm bảo continuity)
- ✅ Fallback về `tblBeginStock` nếu không có dữ liệu
- ✅ Xử lý được cả 2 trường hợp

### Solution 3: Validation và Warning

Thêm validation để cảnh báo khi không match:

```sql
-- Thêm vào cuối stored procedure
IF EXISTS (
    SELECT 1
    FROM tblDailyStock today
    INNER JOIN tblDailyStock yesterday
        ON today.warehouse = yesterday.warehouse
        AND today.Location = yesterday.Location
        AND today.ItemNo = yesterday.ItemNo
        AND yesterday.TransDate = DATEADD(day, -1, today.TransDate)
    WHERE today.TransDate = CONVERT(date, GETDATE())
        AND abs(today.BeginQty - yesterday.EndingQty) > 0.01
)
BEGIN
    PRINT 'WARNING: BeginQty hôm nay không khớp với EndingQty hôm qua!';
    -- Có thể log vào bảng audit
END
```

## 📝 Khuyến nghị

1. **Ngắn hạn**: 
   - Chạy các query validation để xác định scope của vấn đề
   - Xác định nguyên nhân gốc rễ (tblBeginStock không update đúng hay logic sai)

2. **Dài hạn**:
   - Implement Solution 2 (Hybrid) để đảm bảo continuity
   - Thêm validation và logging
   - Document business rules rõ ràng

3. **Best Practice**:
   - Luôn đảm bảo `BeginQty hôm nay = EndingQty hôm qua`
   - Có process để validate data quality
   - Có alert khi phát hiện mismatch

