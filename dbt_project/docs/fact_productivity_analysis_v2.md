# Phân tích chi tiết: fact_productivity vs fact_productivity_optimized (Lần 2)

## ⚠️ Vấn đề với lệnh

### Lỗi cú pháp
```bash
dbt run --select --target prod +fact_productivity_optimized
```

**Vấn đề**: `--target prod` không phải là selection criterion, nó là flag riêng.

**Cú pháp đúng**:
```bash
dbt run --select +fact_productivity_optimized --target prod
```

**Kết quả**: Cả 2 lần chạy đều dùng `target='dev'` (không phải `prod`), nên indexes chưa được tạo.

## 📊 So sánh Performance (Lần 2)

### Kết quả

| Metric | fact_productivity | fact_productivity_optimized | Chênh lệch |
|--------|-------------------|----------------------------|------------|
| **Thời gian model chính** | **16.00s** | **19.04s** | **+3.04s (+19%)** ⚠️ |
| **Tổng thời gian** | **17.14s** | **20.19s** | **+3.05s (+17.8%)** ⚠️ |
| **Số models** | 11 | 8 | -3 models (-27%) |
| **Output rows** | 272,424 | 272,424 | Giống nhau |

### ⚠️ Phát hiện quan trọng

**Optimized version chạy CHẬM HƠN 19%!**

## 🔍 Phân tích nguyên nhân

### 1. **Cấu trúc query khác nhau**

#### fact_productivity (nhanh hơn)
- Sử dụng window functions trực tiếp trên CTE
- Tính `monthly_actualtime` và `monthly_targettime` bằng window function
- Query planner có thể optimize tốt hơn

#### fact_productivity_optimized (chậm hơn)
- Tách riêng `monthly_aggregates` với GROUP BY
- Sau đó JOIN lại với fact table
- Có thể tạo thêm bước intermediate, làm chậm query

### 2. **Query Execution Plan**

**fact_productivity**:
```
Window Function → Direct calculation
(Ít bước hơn, query planner optimize tốt)
```

**fact_productivity_optimized**:
```
GROUP BY → Materialize intermediate → JOIN
(Nhiều bước hơn, có thể không được optimize tốt)
```

### 3. **Indexes chưa được tạo**

- Cả 2 đều chạy với `target='dev'` (schema: `test`)
- Indexes trong config chỉ được tạo khi chạy với `target='prod'`
- Chưa thấy lợi ích của indexes

## 💡 Nguyên nhân cụ thể

### 1. **GROUP BY + JOIN thay vì Window Function**

**fact_productivity** (nhanh):
```sql
sum(total_actualtime) over (
    partition by employee_key, productivity_month_year
) as monthly_actualtime
```

**fact_productivity_optimized** (chậm):
```sql
-- Tách riêng GROUP BY
monthly_aggregates as (
    select employee_key, productivity_month_year, month_key,
           sum(total_actualtime) as monthly_actualtime
    from fact_with_seniority
    group by employee_key, productivity_month_year, month_key
)
-- Sau đó JOIN lại
```

**Vấn đề**: 
- GROUP BY phải materialize intermediate result
- JOIN lại với fact table lớn (272K rows)
- Query planner có thể không optimize tốt

### 2. **Evaluation Rules CTE**

Thêm CTE `evaluation_rules` với UNION ALL có thể:
- Tăng số bước trong execution plan
- Không được optimize tốt như CASE WHEN trực tiếp

### 3. **Nhiều CTE hơn**

- fact_productivity: 9 CTEs
- fact_productivity_optimized: 10 CTEs
- Mỗi CTE thêm một bước trong execution plan

## 🎯 Kết luận

### Về Performance

1. **Hiện tại**: Optimized version **CHẬM HƠN 19%**
2. **Nguyên nhân chính**:
   - GROUP BY + JOIN thay vì Window Function
   - Nhiều CTE hơn
   - Query planner chưa optimize tốt cho cấu trúc mới

### Về Code Quality

1. ✅ **Optimized version vẫn tốt hơn về**:
   - Code structure rõ ràng
   - Dễ maintain
   - Tách biệt business logic
   - Giảm dependencies

2. ⚠️ **Nhưng trade-off**:
   - Performance chậm hơn
   - Cần cân nhắc giữa maintainability và performance

## 🔧 Đề xuất cải thiện

### Option 1: Hybrid Approach
Giữ window functions nhưng cải thiện code structure:

```sql
-- Giữ window function (nhanh)
sum(total_actualtime) over (
    partition by employee_key, productivity_month_year
) as monthly_actualtime
```

Nhưng vẫn:
- Loại bỏ code duplication
- Cải thiện naming
- Tách evaluation logic

### Option 2: Optimize GROUP BY approach
Nếu muốn giữ GROUP BY, cần:
- Thêm indexes trên join keys
- Sử dụng materialized CTE
- Test với EXPLAIN ANALYZE

### Option 3: Revert về window functions
Quay lại dùng window functions nhưng:
- Giữ cải thiện về code structure
- Loại bỏ code duplication
- Cải thiện naming

## 📈 Khuyến nghị

### Ngắn hạn
1. ⚠️ **Không nên thay thế** fact_productivity bằng optimized version hiện tại
2. ✅ **Giữ optimized version** nhưng cần refactor lại:
   - Quay lại dùng window functions
   - Giữ cải thiện về structure
   - Test lại performance

### Dài hạn
1. ✅ **Tạo version 3**: Hybrid approach
   - Giữ window functions (performance)
   - Giữ code improvements (maintainability)
   - Best of both worlds

## 🔄 Next Steps

1. ⏳ Refactor optimized version: quay lại window functions
2. ⏳ Test lại performance
3. ⏳ So sánh với version hiện tại
4. ⏳ Chọn approach tốt nhất
5. ⏳ Deploy khi đã verify

## 📝 Lesson Learned

1. **Performance không phải lúc nào cũng cải thiện khi refactor**
2. **Window functions có thể nhanh hơn GROUP BY + JOIN** trong một số trường hợp
3. **Cần test performance sau mỗi refactor**
4. **Trade-off giữa maintainability và performance cần được cân nhắc**

