# Phân tích Bug trong sp_Insert_tblDailyStock

## 🐛 Vấn đề phát hiện

### Bug chính: Công thức tính Ending SAI

**Dòng 23** - EndingQty:
```sql
-- ❌ SAI - Đang cộng StockOUTQty thay vì trừ
convert(decimal(18,4),(isnull(cc.BeginQty,0)+isnull(bb.StockINQty,0)+isnull(bb.StockOUTQty,0))) EndingQty

-- ✅ ĐÚNG - Phải trừ StockOUTQty
convert(decimal(18,4),(isnull(cc.BeginQty,0)+isnull(bb.StockINQty,0)-isnull(bb.StockOUTQty,0))) EndingQty
```

**Dòng 24** - EndingWeight:
```sql
-- ❌ SAI - Đang cộng StockOUTWeight thay vì trừ
convert(decimal(18,4),(isnull(cc.BeginWeight,0)+isnull(bb.StockINWeight,0)+isnull(bb.StockOUTWeight,0))) as EndingWeight

-- ✅ ĐÚNG - Phải trừ StockOUTWeight
convert(decimal(18,4),(isnull(cc.BeginWeight,0)+isnull(bb.StockINWeight,0)-isnull(bb.StockOUTWeight,0))) as EndingWeight
```

**Dòng 29** - Ending24KWeight:
```sql
-- ❌ SAI - Đang cộng StockOUT24KWeight thay vì trừ
Ending24KWeight= convert(decimal(18,4),(isnull(cc.Begin24KWeight,0)+isnull(bb.StockIN24KWeight,0)+isnull(bb.StockOUT24KWeight,0)))

-- ✅ ĐÚNG - Phải trừ StockOUT24KWeight
Ending24KWeight= convert(decimal(18,4),(isnull(cc.Begin24KWeight,0)+isnull(bb.StockIN24KWeight,0)-isnull(bb.StockOUT24KWeight,0)))
```

## 📊 Tác động

### Ví dụ minh họa:

**Trường hợp đúng**:
- BeginQty: 100
- StockINQty: 50
- StockOUTQty: 30
- **EndingQty đúng**: 100 + 50 - 30 = **120** ✅

**Trường hợp hiện tại (SAI)**:
- BeginQty: 100
- StockINQty: 50
- StockOUTQty: 30
- **EndingQty sai**: 100 + 50 + 30 = **180** ❌

**Sai số**: 180 - 120 = **60** (sai 50% so với giá trị đúng!)

## 🔍 Nguyên nhân

1. **Lỗi logic**: Developer đã viết nhầm dấu `+` thay vì `-` cho StockOUT
2. **Không có validation**: Không có test/validation để kiểm tra công thức
3. **Dữ liệu sai từ nguồn**: Dữ liệu trong `tblDailyStock` đã bị sai từ đầu

## 🔧 Giải pháp

### 1. Sửa Stored Procedure (URGENT)

Xem file `sp_insert_daily_stock_fixed.sql` để có version đã sửa.

### 2. Validate dữ liệu hiện tại

```sql
-- Kiểm tra số lượng records bị ảnh hưởng
SELECT 
    COUNT(*) as total_records,
    SUM(CASE 
        WHEN EndingQty != (BeginQty + StockINQty - StockOUTQty) 
        THEN 1 
        ELSE 0 
    END) as incorrect_records,
    CAST(SUM(CASE 
        WHEN EndingQty != (BeginQty + StockINQty - StockOUTQty) 
        THEN 1 
        ELSE 0 
    END) * 100.0 / COUNT(*) AS DECIMAL(5,2)) as error_percentage
FROM tblDailyStock
WHERE TransDate >= DATEADD(day, -30, GETDATE());
```

### 3. Sửa dữ liệu lịch sử (nếu cần)

```sql
-- Update dữ liệu đã bị sai
UPDATE tblDailyStock
SET 
    EndingQty = BeginQty + StockINQty - StockOUTQty,
    EndingWeight = BeginWeight + StockINWeight - StockOUTWeight,
    Ending24KWeight = Begin24KWeight + StockIN24KWeight - StockOUT24KWeight
WHERE 
    EndingQty != (BeginQty + StockINQty - StockOUTQty)
    OR EndingWeight != (BeginWeight + StockINWeight - StockOUTWeight)
    OR Ending24KWeight != (Begin24KWeight + StockIN24KWeight - StockOUT24KWeight);
```

## ⚠️ Lưu ý

1. **Backup trước khi sửa**: Backup table `tblDailyStock` trước khi update
2. **Test trên môi trường dev**: Test stored procedure đã sửa trên dev trước
3. **Validate sau khi sửa**: Chạy validation query để đảm bảo dữ liệu đúng
4. **Thông báo stakeholders**: Thông báo về bug và plan fix cho team

## 📝 Checklist

- [ ] Backup database
- [ ] Sửa stored procedure
- [ ] Test trên dev environment
- [ ] Validate dữ liệu hiện tại
- [ ] Quyết định có cần sửa dữ liệu lịch sử không
- [ ] Deploy lên production
- [ ] Monitor sau khi deploy

