# YoY Change: Absolute vs Relative

## Tổng quan

Document này giải thích sự khác biệt giữa **Absolute Change** (giá trị tuyệt đối) và **Relative Change** (giá trị tương đối) trong YoY (Year-over-Year) calculations.

## Absolute Change (Giá trị tuyệt đối)

### Công thức
```
YoY Absolute = Current - Last Year
```

### Ví dụ
- **Tháng 1/2024**: `total_leadtime_current` = 18 ngày
- **Tháng 1/2023**: `total_leadtime_last_year` = 15 ngày
- **YoY Absolute** = 18 - 15 = **+3 ngày**

### Ý nghĩa
- **Số ngày thay đổi** (hoặc số % thay đổi cho on-time rate)
- **Dương (+)** = Tăng so với năm trước
- **Âm (-)** = Giảm so với năm trước

### Ưu điểm
- ✅ Dễ hiểu: "Tăng 3 ngày" hoặc "Giảm 2%"
- ✅ Trực quan: Biết được mức độ thay đổi cụ thể

### Nhược điểm
- ⚠️ Khó so sánh khi giá trị gốc khác nhau
- Ví dụ: Tăng 3 ngày từ 15→18 (20%) vs Tăng 3 ngày từ 30→33 (10%)

## Relative Change (Giá trị tương đối, %)

### Công thức
```
YoY Relative (%) = ((Current - Last Year) / Last Year) * 100
```

### Ví dụ
- **Tháng 1/2024**: `total_leadtime_current` = 18 ngày
- **Tháng 1/2023**: `total_leadtime_last_year` = 15 ngày
- **YoY Relative** = ((18 - 15) / 15) * 100 = **+20%**

### Ý nghĩa
- **% thay đổi** so với năm trước
- **Dương (+)** = Tăng % so với năm trước
- **Âm (-)** = Giảm % so với năm trước

### Ưu điểm
- ✅ Dễ so sánh giữa các periods có giá trị gốc khác nhau
- ✅ Phản ánh mức độ thay đổi tương đối
- Ví dụ: Tăng 20% từ 15→18 vs Tăng 10% từ 30→33 (rõ ràng hơn)

### Nhược điểm
- ⚠️ Có thể khó hiểu hơn với người không quen với %
- ⚠️ Cần giá trị gốc > 0 để tính toán

## So sánh

### Ví dụ 1: Leadtime tăng
- **2023**: 15 ngày
- **2024**: 18 ngày

| Metric | Giá trị | Ý nghĩa |
|--------|---------|---------|
| **Absolute** | +3 ngày | Tăng 3 ngày so với năm trước |
| **Relative** | +20% | Tăng 20% so với năm trước |

### Ví dụ 2: Leadtime giảm
- **2023**: 20 ngày
- **2024**: 18 ngày

| Metric | Giá trị | Ý nghĩa |
|--------|---------|---------|
| **Absolute** | -2 ngày | Giảm 2 ngày so với năm trước |
| **Relative** | -10% | Giảm 10% so với năm trước |

### Ví dụ 3: On-time Delivery Rate
- **2023**: 80%
- **2024**: 85%

| Metric | Giá trị | Ý nghĩa |
|--------|---------|---------|
| **Absolute** | +5% | Tăng 5 điểm % so với năm trước |
| **Relative** | +6.25% | Tăng 6.25% so với năm trước ((85-80)/80*100) |

## Khi nào dùng gì?

### Dùng Absolute Change khi:
- ✅ Muốn biết "thay đổi bao nhiêu ngày/% cụ thể"
- ✅ Giá trị gốc tương đối giống nhau
- ✅ Trình bày cho người không quen với %

### Dùng Relative Change khi:
- ✅ Muốn so sánh mức độ thay đổi giữa các periods có giá trị gốc khác nhau
- ✅ Muốn biết "thay đổi bao nhiêu %"
- ✅ Phân tích xu hướng dài hạn

## Trong Model

### Fields có sẵn:

**Absolute Change**:
- `total_leadtime_yoy`: Số ngày thay đổi (dương = tăng, âm = giảm)
- `on_time_delivery_rate_yoy`: Số % thay đổi (dương = tăng, âm = giảm)

**Relative Change**:
- `total_leadtime_yoy_pct`: % thay đổi so với năm trước
- `on_time_delivery_rate_yoy_pct`: % thay đổi so với năm trước

## Khuyến nghị sử dụng

### Cho Executive Summary:
- **Primary**: Dùng **Absolute Change** (dễ hiểu hơn)
  - "Leadtime tăng 3 ngày so với cùng kỳ năm trước"
  - "On-time rate tăng 5% so với cùng kỳ năm trước"

- **Secondary**: Có thể thêm **Relative Change** nếu cần
  - "Leadtime tăng 20% so với cùng kỳ năm trước"

### Cho Detailed Analysis:
- Có thể dùng cả 2 để có góc nhìn đầy đủ
- Absolute: Biết mức độ thay đổi cụ thể
- Relative: So sánh mức độ thay đổi giữa các periods

## Lưu ý

1. **Absolute Change** cho on-time rate: Đơn vị là % (ví dụ: +5% = tăng 5 điểm %)
2. **Relative Change** cho on-time rate: Đơn vị cũng là % (ví dụ: +6.25% = tăng 6.25% so với giá trị gốc)
3. Cả 2 đều hữu ích, tùy vào mục đích sử dụng
