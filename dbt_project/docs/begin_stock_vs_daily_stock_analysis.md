# Phân tích Nguyên nhân: BeginQty ≠ EndingQty (Chi tiết)

## 🔍 Phân tích 2 Stored Procedures

### 1. sp_Insert_tblBeginStock

**Mục đích**: Insert tồn đầu tháng vào `tblBeginStock`

**Logic**:
```sql
Insert into tblBeginStock(BeginMonth, Facility, Warehouse, Location, ItemNo, 
                         OnhandQty, OnhandWeight, ..., InputDate, ...)
select convert(varchar(6),getdate(),112) as BeginMonth,
       a.Facility, a.Warehouse, a.Location, a.ItemNo,
       a.OnhandQty, a.OnhandWeight,  -- Lấy từ MITLOC
       getdate() as InputDate,        -- Ngày hôm nay
       ...
from production..MITLOC as a          -- Bảng tồn kho hiện tại (real-time)
```

**Điểm quan trọng**:
- ✅ `OnhandQty` lấy từ `MITLOC` - bảng tồn kho **hiện tại** (real-time)
- ✅ `InputDate = getdate()` - Ngày hôm nay
- ✅ Chạy vào đầu tháng để lấy tồn đầu tháng

### 2. sp_Insert_tblDailyStock

**Mục đích**: Insert tồn kho hàng ngày vào `tblDailyStock`

**Logic BeginQty**:
```sql
-- CTE cc: Lấy BeginQty từ tblBeginStock
select Convert(date, DateAdd(day,-1,a.InputDate)) as TransDate,
       a.Warehouse, a.Location, ItemNo,
       a.OnhandQty as BeginQty  -- Lấy từ tblBeginStock
from sqlReport..tblBeginStock As a  
where a.Facility ='SIP' and a.Warehouse ='1031' 
And Convert(varchar(8), a.InputDate, 112) = @vDateEndding  -- InputDate = hôm nay
```

**Điểm quan trọng**:
- ✅ `BeginQty` lấy từ `tblBeginStock` có `InputDate = hôm nay`
- ✅ `TransDate = InputDate - 1 day` (hôm qua)
- ✅ Nhưng `OnhandQty` trong `tblBeginStock` là tồn kho **hiện tại** từ `MITLOC`, không phải từ `tblDailyStock`

## 🐛 Nguyên nhân gốc rễ

### Vấn đề chính: Nguồn dữ liệu khác nhau

**BeginQty hôm nay**:
- Lấy từ `tblBeginStock.OnhandQty`
- `tblBeginStock.OnhandQty` = `MITLOC.OnhandQty` (tồn kho hiện tại/real-time)
- Được insert vào đầu tháng hoặc khi chạy `sp_Insert_tblBeginStock`

**EndingQty hôm qua**:
- Lấy từ `tblDailyStock.EndingQty`
- `tblDailyStock.EndingQty` = `BeginQty + StockIN + StockOUT` (tính toán từ giao dịch)
- Được tính từ `tblTransStock` (giao dịch)

### Tại sao không bằng nhau?

#### 1. **Timing Issue - Thời điểm lấy dữ liệu**

**Kịch bản**:
- `sp_Insert_tblBeginStock` chạy vào **đầu tháng** (hoặc một thời điểm cụ thể)
- `MITLOC` là bảng tồn kho **real-time**, được update liên tục
- Khi chạy `sp_Insert_tblDailyStock` hôm nay:
  - Lấy `BeginQty` từ `tblBeginStock` (đã được insert từ đầu tháng)
  - Nhưng `tblBeginStock.OnhandQty` = `MITLOC.OnhandQty` tại thời điểm **đầu tháng**
  - Trong khi `tblDailyStock.EndingQty` hôm qua = tồn kho tính toán **hôm qua**

**Ví dụ**:
```
Ngày 1/12: sp_Insert_tblBeginStock chạy
  → tblBeginStock.OnhandQty = MITLOC.OnhandQty = 100 (tồn đầu tháng)

Ngày 2/12: sp_Insert_tblDailyStock chạy
  → BeginQty = 100 (từ tblBeginStock)
  → StockIN = 50, StockOUT = -30
  → EndingQty = 100 + 50 + (-30) = 120

Ngày 3/12: sp_Insert_tblDailyStock chạy
  → BeginQty = 100 (vẫn từ tblBeginStock của ngày 1/12) ❌
  → Nên là: BeginQty = 120 (EndingQty của ngày 2/12) ✅
```

#### 2. **Data Source Mismatch**

**MITLOC vs tblDailyStock**:
- `MITLOC`: Tồn kho **thực tế** trong hệ thống (có thể có điều chỉnh, kiểm kê, etc.)
- `tblDailyStock`: Tồn kho **tính toán** từ giao dịch (chỉ tính từ StockIN/StockOUT)

**Các trường hợp có thể xảy ra**:
- ✅ **Điều chỉnh tồn kho**: Có điều chỉnh trong `MITLOC` nhưng không có giao dịch trong `tblTransStock`
- ✅ **Kiểm kê**: Có kiểm kê thực tế, `MITLOC` được update nhưng `tblDailyStock` không reflect
- ✅ **Giao dịch chưa được tính**: Có giao dịch trong `tblTransStock` nhưng chưa được tính vào `tblDailyStock`
- ✅ **Giao dịch bị trùng lặp hoặc thiếu**: Logic tính toán trong `sp_Insert_tblDailyStock` có thể bỏ sót hoặc tính trùng

#### 3. **Logic BeginQty không đúng**

**Vấn đề**:
- `sp_Insert_tblDailyStock` lấy `BeginQty` từ `tblBeginStock` có `InputDate = hôm nay`
- Nhưng `tblBeginStock` chỉ được insert vào **đầu tháng**
- Với các ngày khác trong tháng, `tblBeginStock` không có record với `InputDate = hôm nay`
- → `BeginQty` sẽ là NULL hoặc lấy từ record đầu tháng

**Kịch bản**:
```
Ngày 1/12: sp_Insert_tblBeginStock chạy
  → tblBeginStock có record: InputDate = 1/12, OnhandQty = 100

Ngày 2/12: sp_Insert_tblDailyStock chạy
  → Tìm tblBeginStock có InputDate = 2/12 → KHÔNG TÌM THẤY
  → BeginQty = NULL hoặc lấy từ record 1/12 (nếu logic join cho phép)

Ngày 3/12: sp_Insert_tblDailyStock chạy
  → Tương tự, không có record InputDate = 3/12
```

## 🔧 Giải pháp

### Solution 1: Sửa sp_Insert_tblDailyStock để dùng EndingQty hôm qua

**Thay đổi CTE `cc`**:

```sql
left join 
(select Convert(date, a.TransDate) as TransDate,
        a.warehouse, a.Location, a.ItemNo,
        a.EndingQty as BeginQty,           -- Lấy EndingQty của ngày trước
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
- ⚠️ Ngày đầu tiên của tháng sẽ không có `EndingQty` của ngày trước

### Solution 2: Hybrid - Ưu tiên EndingQty, fallback về tblBeginStock

```sql
left join 
(select Convert(date, COALESCE(ds.TransDate, DATEADD(day,-1,bs.InputDate))) as TransDate,
        COALESCE(ds.warehouse, bs.Warehouse) as warehouse,
        COALESCE(ds.Location, bs.Location) as Location,
        COALESCE(ds.ItemNo, bs.ItemNo) as ItemNo,
        -- Ưu tiên EndingQty từ tblDailyStock, nếu không có thì dùng tblBeginStock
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
- ✅ Fallback về `tblBeginStock` cho ngày đầu tháng
- ✅ Xử lý được cả 2 trường hợp

### Solution 3: Sửa sp_Insert_tblBeginStock để dùng EndingQty

**Thay đổi logic trong `sp_Insert_tblBeginStock`**:

```sql
-- Thay vì lấy từ MITLOC, lấy từ tblDailyStock của ngày cuối tháng trước
Insert into tblBeginStock(...)
select convert(varchar(6),getdate(),112) as BeginMonth,
       ds.Facility, ds.warehouse, ds.Location, ds.ItemNo,
       ds.EndingQty as OnhandQty,        -- Lấy EndingQty của ngày cuối tháng trước
       ds.EndingWeight as OnhandWeight,
       ...
from tblDailyStock ds
where ds.TransDate = (SELECT MAX(TransDate) 
                      FROM tblDailyStock 
                      WHERE TransDate < DATEADD(month, DATEDIFF(month, 0, GETDATE()), 0))
```

**Ưu điểm**:
- ✅ Đảm bảo `tblBeginStock` = `EndingQty` của ngày cuối tháng trước
- ✅ Logic nhất quán

**Nhược điểm**:
- ⚠️ Cần đảm bảo `tblDailyStock` đã có dữ liệu đầy đủ
- ⚠️ Thay đổi logic nghiệp vụ (có thể ảnh hưởng các process khác)

## 📊 Query để kiểm tra

### Query 1: So sánh BeginQty vs EndingQty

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
WHERE today.TransDate >= DATEADD(day, -7, GETDATE())
    AND (abs(today.BeginQty - COALESCE(yesterday.EndingQty, 0)) > 0.01)
ORDER BY abs(today.BeginQty - COALESCE(yesterday.EndingQty, 0)) DESC;
```

### Query 2: Kiểm tra tblBeginStock vs MITLOC

```sql
-- So sánh tblBeginStock với MITLOC
SELECT 
    bs.InputDate,
    bs.Warehouse,
    bs.Location,
    bs.ItemNo,
    bs.OnhandQty as begin_stock_qty,
    m.OnhandQty as mitloc_qty,
    bs.OnhandQty - m.OnhandQty as difference
FROM sqlReport..tblBeginStock bs
LEFT JOIN production..MITLOC m
    ON bs.Facility = m.Facility
    AND bs.Warehouse = m.Warehouse
    AND bs.Location = m.Location
    AND bs.ItemNo = m.ItemNo
WHERE bs.Facility = 'SIP' 
    AND bs.Warehouse = '1031'
    AND CONVERT(varchar(8), bs.InputDate, 112) >= CONVERT(varchar(8), DATEADD(day, -7, GETDATE()), 112)
    AND (abs(bs.OnhandQty - COALESCE(m.OnhandQty, 0)) > 0.01 OR m.ItemNo IS NULL)
ORDER BY abs(bs.OnhandQty - COALESCE(m.OnhandQty, 0)) DESC;
```

### Query 3: Kiểm tra timing của sp_Insert_tblBeginStock

```sql
-- Xem khi nào sp_Insert_tblBeginStock được chạy
SELECT 
    InputDate,
    COUNT(*) as record_count,
    MIN(InputDate) as first_date,
    MAX(InputDate) as last_date
FROM sqlReport..tblBeginStock
WHERE Facility = 'SIP' 
    AND Warehouse = '1031'
GROUP BY InputDate
ORDER BY InputDate DESC;
```

## 📝 Khuyến nghị

### Ngắn hạn
1. ✅ Chạy các query validation để xác định scope
2. ✅ Xác định timing của `sp_Insert_tblBeginStock` (chạy khi nào?)
3. ✅ So sánh `MITLOC` vs `tblDailyStock` để tìm mismatch

### Dài hạn
1. ✅ **Implement Solution 2 (Hybrid)** - Ưu tiên EndingQty, fallback về tblBeginStock
2. ✅ Thêm validation và logging
3. ✅ Document business rules rõ ràng
4. ✅ Cân nhắc sửa `sp_Insert_tblBeginStock` để dùng EndingQty thay vì MITLOC

### Best Practice
- ✅ Luôn đảm bảo `BeginQty hôm nay = EndingQty hôm qua`
- ✅ Có process để validate data quality
- ✅ Có alert khi phát hiện mismatch
- ✅ Document rõ ràng nguồn dữ liệu và logic tính toán

