# Power BI DAX Measures Guide - Leadtime Report

## Tổng quan

Document này hướng dẫn tạo DAX measures trong Power BI để sử dụng leadtime metrics linh hoạt trong nhiều ngữ cảnh khác nhau.

## Ngữ cảnh sử dụng

### 1. Ngữ cảnh Order ID (một dòng = một order)
- Table/Matrix với `order_id` trong rows
- Cần hiển thị leadtime của từng order cụ thể

### 2. Ngữ cảnh Aggregate (cả xưởng, customer, tháng)
- Card/Chart không có `order_id` trong context
- Cần hiển thị leadtime tổng hợp của nhiều orders

## Data Model Structure

### Tables
- `khsx_fact_leadtime_order`: Order-level metrics
- `khsx_fact_leadtime_bag`: Bag-level metrics (for F2L calculation in aggregate context)

### Relationships
- `khsx_fact_leadtime_bag[order_id]` → `khsx_fact_leadtime_order[order_id]` (One-to-Many)

## Phân biệt: Weighted Average F2L vs F2L thực sự

### ⚠️ QUAN TRỌNG: Cả 2 cách đều đúng, tùy vào mục đích sử dụng!

### Weighted Average F2L
**Công thức**: `SUM(po_f2l_weighted_total_leadtime) / SUM(po_actual_qty)`

**Ý nghĩa**: Trung bình có trọng số của F2L các orders

**Khi nào dùng**: 
- ✅ **Leadtime của xưởng** (theo nghĩa trung bình hiệu suất) - **ĐÂY LÀ CÁCH ĐÚNG**
- ✅ So sánh hiệu suất giữa các periods (tháng, quý, năm)
- ✅ Có thể dùng cho toàn bộ dữ liệu hoặc filter theo tháng/quý/năm

**Ví dụ**:
- Order 1: F2L = 10 ngày, qty = 100
- Order 2: F2L = 15 ngày, qty = 200
- Weighted Avg F2L = (10×100 + 15×200) / 300 = 13.3 ngày
- **Đây là leadtime đại diện của xưởng** (trung bình có trọng số)

### F2L thực sự (True F2L)
**Công thức**: `MAX(packing_date) - MIN(planned_date)` của tất cả bags **TRONG MỘT BATCH/GROUP SẢN XUẤT CÙNG LÚC**

**Ý nghĩa**: Thời gian từ bag đầu tiên đến bag cuối cùng trong một nhóm được sản xuất cùng lúc

**⚠️ LƯU Ý QUAN TRỌNG**: 
- F2L thực sự **CHỈ có ý nghĩa khi các orders/bags được sản xuất trong cùng một batch/group cụ thể**
- **KHÔNG có ý nghĩa** nếu chỉ filter theo tháng/customer mà không có logic business về "batch sản xuất cùng lúc"
- **Ví dụ sai**: Filter theo tháng 1/2024, có 10 orders:
  - Order 1: planned 01/01, leadtime 10 ngày → packing 11/01
  - Order 10: planned 31/01, leadtime 10 ngày → packing 10/02
  - F2L = 10/02 - 01/01 = 40 ngày ❌ (KHÔNG đúng! Các orders không sản xuất cùng lúc)
  - **Đúng**: Dùng Weighted Average F2L = 10 ngày ✅

**Khi nào dùng**:
- ✅ Khi có một **batch/group sản xuất cụ thể** (ví dụ: cùng một production run, cùng một lệnh sản xuất)
- ✅ Khi các orders được sản xuất **cùng lúc** (không phải chỉ cùng tháng/customer)
- ✅ Lập kế hoạch cho một batch cụ thể
- ✅ Cam kết thời gian cho một nhóm orders được sản xuất cùng lúc

**Ví dụ đúng** (có batch sản xuất cùng lúc):
- **Batch sản xuất ngày 5/1/2024**: 
  - Order 1: Bag đầu vào ngày 5/1, bag cuối ra ngày 15/1
  - Order 2: Bag đầu vào ngày 5/1, bag cuối ra ngày 20/1
  - F2L thực sự = MAX(20/1) - MIN(5/1) = 15 ngày ✅
  - (Các orders bắt đầu cùng lúc, chỉ khác thời gian hoàn thành)

**Ví dụ sai** (chỉ filter theo tháng, không có batch):
- **Tháng 1/2024** (10 orders, không sản xuất cùng lúc):
  - Order 1: planned 01/01, packing 11/01 (leadtime 10 ngày)
  - Order 10: planned 31/01, packing 10/02 (leadtime 10 ngày)
  - F2L = 10/02 - 01/01 = 40 ngày ❌ (KHÔNG đúng!)
  - **Đúng**: Dùng Weighted Average F2L = 10 ngày ✅

**Ví dụ sai** (không có filter):
- **Toàn bộ dữ liệu 2022-2025**:
  - F2L = MAX(31/12/2025) - MIN(1/1/2022) = 3 năm ❌
  - **KHÔNG có ý nghĩa!**

### So sánh

| Metric | Công thức | Ý nghĩa | Use Case | Filter Required |
|--------|-----------|---------|----------|-----------------|
| **Weighted Avg F2L** | `SUM(po_f2l_weighted_total_leadtime) / SUM(po_actual_qty)` | Trung bình F2L của các orders | **Leadtime của xưởng**, Phân tích hiệu suất trung bình | Không bắt buộc (có thể dùng cho toàn bộ dữ liệu) |
| **F2L thực sự** | `MAX(packing_date) - MIN(planned_date)` | Thời gian hoàn thành của một batch sản xuất cùng lúc | Lập kế hoạch, cam kết thời gian cho một batch cụ thể | **BẮT BUỘC** (phải có logic batch: cùng production run, cùng lệnh sản xuất) |

### Khuyến nghị sử dụng

**Cho "Leadtime của xưởng"**:
- ✅ **Dùng Weighted Average F2L**: `SUM(po_f2l_weighted_total_leadtime) / SUM(po_actual_qty)`
- Đây là cách đúng để đo lường hiệu suất trung bình của xưởng
- Có thể dùng cho toàn bộ dữ liệu hoặc filter theo tháng/quý/năm

**Cho "F2L thực sự"**:
- ✅ **Chỉ dùng khi có batch sản xuất cùng lúc**: cùng production run, cùng lệnh sản xuất
- ❌ **KHÔNG dùng** chỉ filter theo tháng/customer (các orders không sản xuất cùng lúc)
- ❌ **KHÔNG dùng** cho toàn bộ dữ liệu không có filter

## DAX Measures

### 1. Weighted Average Leadtime

**Measure Name**: `Leadtime Weighted Avg`

**DAX Formula**:
```dax
Leadtime Weighted Avg = 
DIVIDE(
    SUM(khsx_fact_leadtime_order[sum_weighted_total_leadtime]),
    SUM(khsx_fact_leadtime_order[qty_with_total_leadtime]),
    0
)
```

**Cách hoạt động**:
- **Ngữ cảnh order_id**: 
  - `SUM(sum_weighted_total_leadtime)` = `sum_weighted_total_leadtime` của order đó
  - `SUM(qty_with_total_leadtime)` = `qty_with_total_leadtime` của order đó
  - Kết quả = `po_weighted_avg_total_leadtime` của order đó
  
- **Ngữ cảnh aggregate**:
  - `SUM(sum_weighted_total_leadtime)` = tổng weighted leadtime của tất cả orders
  - `SUM(qty_with_total_leadtime)` = tổng qty của tất cả orders
  - Kết quả = weighted average của tất cả orders

**Ví dụ sử dụng**:
- Table với `order_id`: Hiển thị weighted average leadtime của từng order
- Card tổng hợp: Hiển thị weighted average leadtime của toàn bộ xưởng

### 2. Leadtime của xưởng (F2L Weighted Average)

**Measure Name**: `Leadtime Xưởng (F2L Weighted Avg)`

**DAX Formula**:
```dax
Leadtime Xưởng (F2L Weighted Avg) = 
DIVIDE(
    SUM(khsx_fact_leadtime_order[po_f2l_weighted_total_leadtime]),
    SUM(khsx_fact_leadtime_order[po_actual_qty]),
    0
)
```

**Cách hoạt động**:
- **Ngữ cảnh order_id**: 
  - Trả về F2L của order đó (tương đương `po_f2l_total_leadtime`)
  
- **Ngữ cảnh aggregate**:
  - Trả về weighted average F2L của tất cả orders trong ngữ cảnh
  - **Đây là leadtime đại diện của xưởng** (trung bình có trọng số)

**Ví dụ sử dụng**:
- Card "Leadtime của xưởng": Hiển thị trung bình F2L có trọng số
- Chart theo tháng: So sánh leadtime xưởng giữa các tháng
- Có thể dùng cho toàn bộ dữ liệu hoặc filter theo period

**Lưu ý**: 
- Đây là cách đúng để đo "leadtime của xưởng"
- Khác với F2L thực sự (từ bag đầu đến bag cuối) - chỉ dùng khi có filter cụ thể

### 3. F2L Leadtime (True F2L - chỉ dùng khi có filter)

**Measure Name**: `Leadtime F2L`

**⚠️ LƯU Ý QUAN TRỌNG**: 
- F2L thực sự **CHỈ có ý nghĩa khi các orders được sản xuất trong cùng một batch** (cùng production run, cùng lệnh sản xuất)
- **KHÔNG có ý nghĩa** nếu chỉ filter theo tháng/customer mà các orders không sản xuất cùng lúc
- **Ví dụ**: Tháng 1 có 10 orders, order đầu tháng planned 01/01, order cuối tháng planned 31/01
  - F2L = 31/01 - 01/01 = 30 ngày ❌ (KHÔNG đúng! Các orders không sản xuất cùng lúc)
  - **Đúng**: Dùng Weighted Average F2L để biết leadtime trung bình ✅

**DAX Formula (Option 1 - Recommended, với filter check)**:
```dax
Leadtime F2L = 
IF(
    HASONEVALUE(khsx_fact_leadtime_order[order_id]),
    -- Ngữ cảnh order_id: dùng F2L không weighted
    VALUES(khsx_fact_leadtime_order[po_f2l_total_leadtime]),
    -- Ngữ cảnh aggregate: tính từ bag level (MIN/MAX dates)
    -- LƯU Ý: Chỉ có ý nghĩa khi có filter (tháng, customer, etc.)
    IF(
        COUNTROWS(FILTER(ALL(khsx_fact_leadtime_bag), khsx_fact_leadtime_bag[planned_date] IS NOT NULL)) > 0,
        MAX(khsx_fact_leadtime_bag[packing_date]) - 
        MIN(khsx_fact_leadtime_bag[planned_date]),
        BLANK()
    )
)
```

**DAX Formula (Option 2 - Simpler, using order-level min/max, với filter check)**:
```dax
Leadtime F2L = 
IF(
    HASONEVALUE(khsx_fact_leadtime_order[order_id]),
    -- Ngữ cảnh order_id: dùng F2L không weighted
    VALUES(khsx_fact_leadtime_order[po_f2l_total_leadtime]),
    -- Ngữ cảnh aggregate: dùng MIN/MAX từ order level
    -- LƯU Ý: Chỉ có ý nghĩa khi có filter (tháng, customer, etc.)
    IF(
        COUNTROWS(FILTER(ALL(khsx_fact_leadtime_order), khsx_fact_leadtime_order[min_planned_date] IS NOT NULL)) > 0,
        MAX(khsx_fact_leadtime_order[max_packing_date]) - 
        MIN(khsx_fact_leadtime_order[min_planned_date]),
        BLANK()
    )
)
```

**DAX Formula (Option 3 - Đơn giản nhất, NHƯNG CHỈ DÙNG KHI CÓ BATCH)**:
```dax
Leadtime F2L = 
IF(
    HASONEVALUE(khsx_fact_leadtime_order[order_id]),
    -- Ngữ cảnh order_id: dùng F2L không weighted
    VALUES(khsx_fact_leadtime_order[po_f2l_total_leadtime]),
    -- Ngữ cảnh aggregate: dùng MIN/MAX từ order level
    -- ⚠️ CHỈ DÙNG KHI CÁC ORDERS ĐƯỢC SẢN XUẤT CÙNG LÚC (cùng batch)
    -- KHÔNG dùng chỉ filter theo tháng/customer (sẽ sai!)
    MAX(khsx_fact_leadtime_order[max_packing_date]) - 
    MIN(khsx_fact_leadtime_order[min_planned_date])
)
```

**⚠️ QUAN TRỌNG**: Option 3 chỉ đúng khi các orders trong context được sản xuất cùng lúc (cùng batch). Nếu chỉ filter theo tháng/customer mà các orders không sản xuất cùng lúc, kết quả sẽ sai. Trong trường hợp đó, nên dùng Weighted Average F2L thay vì F2L thực sự.

**Cách hoạt động**:
- **Ngữ cảnh order_id**: 
  - `HASONEVALUE(order_id)` = TRUE
  - Trả về `po_f2l_total_leadtime` của order đó (F2L không weighted)
  
- **Ngữ cảnh aggregate**:
  - `HASONEVALUE(order_id)` = FALSE
  - Tính F2L từ bag level: `MAX(packing_date) - MIN(planned_date)` của tất cả bags trong ngữ cảnh
  - Hoặc từ order level: `MAX(max_packing_date) - MIN(min_planned_date)` của tất cả orders
  - ⚠️ **CHỈ ĐÚNG khi các orders được sản xuất cùng lúc** (cùng batch)
  - ❌ **SAI nếu các orders không sản xuất cùng lúc** (ví dụ: chỉ filter theo tháng)

**⚠️ KHI NÀO DÙNG CÁCH NÀO?**

### Cách 1: Weighted Average F2L
**Công thức**: `SUM(po_f2l_weighted_total_leadtime) / SUM(po_actual_qty)`

**Dùng khi**:
- ✅ Muốn biết "leadtime trung bình của xưởng" (hiệu suất trung bình)
- ✅ So sánh hiệu suất giữa các periods
- ✅ **Dùng cho mọi trường hợp**: toàn bộ dữ liệu, filter theo tháng/quý/năm, customer, etc.
- ✅ **Đây là cách đúng** để đo leadtime khi các orders không sản xuất cùng lúc

**Ví dụ**:
```
Order 1: F2L = 10 ngày, qty = 100
Order 2: F2L = 15 ngày, qty = 200
Weighted Avg F2L = (10×100 + 15×200) / 300 = 13.3 ngày
→ Đây là leadtime đại diện của xưởng (trung bình có trọng số)
```

**Ví dụ thực tế** (tháng 1/2024, 10 orders không sản xuất cùng lúc):
```
Order 1: planned 01/01, F2L = 10 ngày, qty = 100
Order 10: planned 31/01, F2L = 10 ngày, qty = 200
Weighted Avg F2L = 10 ngày ✅ (Đúng! Leadtime trung bình)
F2L thực sự = 31/01 - 01/01 = 30 ngày ❌ (Sai! Các orders không sản xuất cùng lúc)
```

### Cách 2: F2L thực sự
**Công thức**: `MAX(packing_date) - MIN(planned_date)` **TRONG MỘT BATCH SẢN XUẤT CÙNG LÚC**

**Dùng khi**:
- ✅ Muốn biết "khi nào một batch cụ thể hoàn thành" (từ bag đầu đến bag cuối)
- ✅ Lập kế hoạch cho một batch/group được sản xuất cùng lúc
- ⚠️ **BẮT BUỘC**: Phải có logic batch (cùng production run, cùng lệnh sản xuất)
- ❌ **KHÔNG dùng** chỉ filter theo tháng/customer (các orders không sản xuất cùng lúc)

**Ví dụ đúng** (có batch sản xuất cùng lúc):
```
Batch sản xuất ngày 5/1/2024 (các orders bắt đầu cùng lúc):
  Order 1: Bag đầu vào ngày 5/1, bag cuối ra ngày 15/1
  Order 2: Bag đầu vào ngày 5/1, bag cuối ra ngày 20/1
  F2L thực sự = MAX(20/1) - MIN(5/1) = 15 ngày ✅
  (Các orders bắt đầu cùng lúc, chỉ khác thời gian hoàn thành)
```

**Ví dụ sai** (chỉ filter theo tháng, không có batch):
```
Tháng 1/2024 (10 orders, không sản xuất cùng lúc):
  Order 1: planned 01/01, packing 11/01 (leadtime 10 ngày)
  Order 10: planned 31/01, packing 10/02 (leadtime 10 ngày)
  F2L thực sự = 10/02 - 01/01 = 40 ngày ❌ (KHÔNG đúng!)
  → Các orders không sản xuất cùng lúc, nên F2L không có ý nghĩa
  → Đúng: Dùng Weighted Average F2L = 10 ngày ✅
```

**Ví dụ sai** (không có filter):
```
Toàn bộ dữ liệu 2022-2025:
  F2L = MAX(31/12/2025) - MIN(1/1/2022) = 3 năm ❌
  KHÔNG có ý nghĩa!
```

**Kết luận**:
- **Weighted Average F2L**: Dùng cho "leadtime của xưởng" (trung bình hiệu suất) - **Dùng cho mọi trường hợp**
- **F2L thực sự**: Dùng cho "khi nào batch cụ thể hoàn thành" (phải có logic batch sản xuất cùng lúc)
- **Trong hầu hết trường hợp**: Dùng Weighted Average F2L
- **F2L thực sự**: Chỉ dùng khi có batch sản xuất cùng lúc (hiếm khi cần)

**Lưu ý**:
- Option 1 chính xác hơn (tính từ bag level)
- Option 2 đơn giản hơn (tính từ order level min/max dates)
- Nên dùng Option 1 nếu có relationship với `khsx_fact_leadtime_bag`

**Ví dụ sử dụng**:
- Table với `order_id`: Hiển thị F2L leadtime của từng order
- Card tổng hợp: Hiển thị F2L leadtime của toàn bộ xưởng (từ bag đầu tiên đến bag cuối cùng)

### 4. F2L Leadtime by Stage

**Measure Name**: `Leadtime F2L Plan`, `Leadtime F2L TSX`, etc.

**DAX Formula (Example for Plan)**:
```dax
Leadtime F2L Plan = 
IF(
    HASONEVALUE(khsx_fact_leadtime_order[order_id]),
    VALUES(khsx_fact_leadtime_order[po_f2l_plan_leadtime]),
    MAX(khsx_fact_leadtime_order[max_date_in_wip]) - 
    MIN(khsx_fact_leadtime_order[min_planned_date])
)
```

**Tương tự cho các stages khác**:
- TSX: `max_casting_date - min_date_in_wip`
- XSX: `max_packing_date - min_casting_date`
- WIP: `max_packing_date - min_date_in_wip`
- Packing: `max_invoice_date - min_packing_date`

### 5. Weighted Average Leadtime by Stage

**Measure Name**: `Leadtime Weighted Avg Plan`, `Leadtime Weighted Avg TSX`, etc.

**DAX Formula (Example for Plan)**:
```dax
Leadtime Weighted Avg Plan = 
DIVIDE(
    SUM(khsx_fact_leadtime_order[sum_weighted_plan_leadtime]),
    SUM(khsx_fact_leadtime_order[qty_with_plan_leadtime]),
    0
)
```

**Tương tự cho các stages khác**:
- TSX: `sum_weighted_tsx_leadtime / qty_with_tsx_leadtime`
- XSX: `sum_weighted_xsx_leadtime / qty_with_xsx_leadtime`
- WIP: `sum_weighted_wip_leadtime / qty_with_wip_leadtime`
- Packing: `sum_weighted_packing_leadtime / qty_with_packing_leadtime`

## Usage Examples

### Example 1: Table với Order ID

**Visual**: Table
**Columns**: 
- `order_id`
- `Leadtime Weighted Avg` (measure)
- `Leadtime F2L` (measure)

**Kết quả**:
- Mỗi dòng hiển thị leadtime của một order
- Weighted Avg = `po_weighted_avg_total_leadtime` của order đó
- F2L = `po_f2l_total_leadtime` của order đó

### Example 2: Card tổng hợp

**Visual**: Card
**Measure**: `Leadtime Weighted Avg` hoặc `Leadtime F2L`

**Kết quả**:
- Weighted Avg = Weighted average của tất cả orders
- F2L = F2L của toàn bộ xưởng (từ bag đầu tiên đến bag cuối cùng)

### Example 3: Chart theo Customer

**Visual**: Bar Chart
**Axis**: `customer_code`
**Values**: 
- `Leadtime Weighted Avg` (measure)
- `Leadtime F2L` (measure)

**Kết quả**:
- Mỗi bar hiển thị leadtime của một customer
- Weighted Avg = Weighted average của tất cả orders của customer đó
- F2L = F2L của tất cả orders của customer đó (từ bag đầu tiên đến bag cuối cùng)

### Example 4: Waterfall Chart

**Visual**: Waterfall Chart
**Category**: Stages (Plan, TSX, XSX, Packing)
**Values**: 
- `Leadtime Weighted Avg Plan`
- `Leadtime Weighted Avg TSX`
- `Leadtime Weighted Avg XSX`
- `Leadtime Weighted Avg Packing`

**Kết quả**:
- Hiển thị weighted average leadtime của từng stage
- Có thể filter theo customer, tháng, etc.

## Best Practices

### 1. Luôn dùng Measures thay vì Columns trực tiếp
- ✅ Dùng: `Leadtime Weighted Avg` (measure)
- ❌ Tránh: `po_weighted_avg_total_leadtime` (column) trong aggregate context

### 2. Kiểm tra ngữ cảnh trước khi tính toán
- Dùng `HASONEVALUE()` để xác định ngữ cảnh
- Tính toán phù hợp với từng ngữ cảnh

### 3. Sử dụng DIVIDE() thay vì phép chia trực tiếp
- Tránh lỗi chia cho 0
- Xử lý NULL values tốt hơn

### 4. Performance Optimization
- Measures được tính toán tại query time
- Cân nhắc materialize một số calculations nếu cần thiết

## Troubleshooting

### Vấn đề 1: F2L trả về giá trị rất lớn hoặc không đúng (ví dụ: 30 ngày trong khi mỗi order chỉ 10 ngày)
**Nguyên nhân**: 
- Đang tính F2L trên toàn bộ dữ liệu không có filter (ví dụ: 3 năm)
- HOẶC đang tính F2L cho các orders không sản xuất cùng lúc (ví dụ: filter theo tháng, order đầu tháng planned 01/01, order cuối tháng planned 31/01 → F2L = 30 ngày, nhưng mỗi order chỉ 10 ngày)

**Giải pháp**: 
- **Trong hầu hết trường hợp**: Dùng Weighted Average F2L (`SUM(po_f2l_weighted_total_leadtime) / SUM(po_actual_qty)`)
- **F2L thực sự**: CHỈ dùng khi có batch sản xuất cùng lúc (cùng production run, cùng lệnh sản xuất)
- **KHÔNG dùng F2L thực sự** chỉ filter theo tháng/customer (các orders không sản xuất cùng lúc)

### Vấn đề 2: Weighted Average không đúng
**Nguyên nhân**: Đang SUM trực tiếp `po_weighted_avg_total_leadtime`
**Giải pháp**: Dùng `sum_weighted_total_leadtime / qty_with_total_leadtime`

### Vấn đề 3: Measure trả về giá trị không đúng trong table
**Nguyên nhân**: Context không được filter đúng
**Giải pháp**: Kiểm tra filters và relationships trong Power BI model

### Vấn đề 4: Không biết dùng Weighted Average F2L hay F2L thực sự
**Nguyên nhân**: Chưa hiểu rõ sự khác biệt
**Giải pháp**:
- **"Leadtime của xưởng"** → Dùng Weighted Average F2L (dùng cho mọi trường hợp)
- **"Khi nào batch cụ thể hoàn thành"** → Dùng F2L thực sự (CHỈ khi có batch sản xuất cùng lúc)
- **Quy tắc**: Nếu các orders không sản xuất cùng lúc → Dùng Weighted Average F2L

## Summary

### Khi nào dùng gì?

| Ngữ cảnh | Weighted Average | F2L |
|----------|------------------|-----|
| **Order ID** | `po_weighted_avg_total_leadtime` (column) hoặc measure | `po_f2l_total_leadtime` (column) hoặc measure |
| **Aggregate - Leadtime xưởng** | Measure `Leadtime Weighted Avg` hoặc `Leadtime Xưởng (F2L Weighted Avg)` | **KHÔNG dùng F2L thực sự** (chỉ dùng weighted average) |
| **Aggregate - F2L thực sự** | - | Measure `Leadtime F2L` (**CHỈ dùng khi có batch sản xuất cùng lúc**: cùng production run, cùng lệnh sản xuất) |

### ⚠️ Lưu ý quan trọng

1. **"Leadtime của xưởng"** = Weighted Average F2L
   - Dùng: `SUM(po_f2l_weighted_total_leadtime) / SUM(po_actual_qty)`
   - Có thể dùng cho toàn bộ dữ liệu hoặc filter theo period
   - **Dùng cho mọi trường hợp** (kể cả khi các orders không sản xuất cùng lúc)

2. **"F2L thực sự"** = MAX - MIN dates
   - Dùng: `MAX(packing_date) - MIN(planned_date)`
   - **CHỈ dùng khi có batch sản xuất cùng lúc** (cùng production run, cùng lệnh sản xuất)
   - **KHÔNG dùng** chỉ filter theo tháng/customer (các orders không sản xuất cùng lúc → sẽ sai!)
   - **KHÔNG dùng** cho toàn bộ dữ liệu (sẽ ra 3 năm nếu data từ 2022-2025)

3. **Quy tắc đơn giản**:
   - Nếu các orders **không sản xuất cùng lúc** → Dùng Weighted Average F2L
   - Nếu các orders **sản xuất cùng lúc** (cùng batch) → Có thể dùng F2L thực sự
   - **Trong hầu hết trường hợp**: Dùng Weighted Average F2L

### Measures cần tạo

1. ✅ `Leadtime Weighted Avg` - Weighted average total leadtime (từ bag level)
2. ✅ `Leadtime Xưởng (F2L Weighted Avg)` - Leadtime của xưởng (weighted average F2L)
3. ✅ `Leadtime F2L` - F2L thực sự (chỉ dùng khi có filter cụ thể)
3. ✅ `Leadtime Weighted Avg Plan` - Weighted average plan leadtime
4. ✅ `Leadtime Weighted Avg TSX` - Weighted average TSX leadtime
5. ✅ `Leadtime Weighted Avg XSX` - Weighted average XSX leadtime
6. ✅ `Leadtime Weighted Avg WIP` - Weighted average WIP leadtime
7. ✅ `Leadtime Weighted Avg Packing` - Weighted average packing leadtime
8. ✅ `Leadtime F2L Plan` - F2L plan leadtime
9. ✅ `Leadtime F2L TSX` - F2L TSX leadtime
10. ✅ `Leadtime F2L XSX` - F2L XSX leadtime
11. ✅ `Leadtime F2L WIP` - F2L WIP leadtime
12. ✅ `Leadtime F2L Packing` - F2L packing leadtime
