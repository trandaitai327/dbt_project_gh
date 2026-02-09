# Power BI Dashboard Guide: Executive Summary - Leadtime Report

## Framework: Question - Insight - Action

Document này hướng dẫn tạo Executive Summary dashboard trong Power BI, áp dụng framework **Question - Insight - Action** để đảm bảo mỗi visualization đều gắn liền với một câu hỏi cụ thể và hành động rõ ràng.

---

## 1. Setup & Relationships

### 1.1 Import Models vào Power BI

1. **Get Data** → **PostgreSQL database**
2. Import các tables sau:
   - `khsx_fact_leadtime_executive_summary` (Primary table)
   - `khsx_dim_date` (Time dimension - nếu có)
   - `khsx_fact_leadtime_order` (Optional, cho drill-down)
   - `khsx_fact_leadtime_bag` (Optional, cho drill-down)

### 1.2 Setup Relationships

```
khsx_dim_date[date_key] (1) → khsx_fact_leadtime_executive_summary[planned_date_key] (*)
khsx_dim_date[date_key] (1) → khsx_fact_leadtime_executive_summary[packing_date_key] (*)
```

**Lưu ý**: 
- `planned_date_key` → Relationship với `dim_date` để phân tích theo tháng nhận đơn
- `packing_date_key` → Relationship với `dim_date` để phân tích theo tháng hoàn thành
- Có thể cần tạo 2 bản copy của `dim_date` hoặc dùng role-playing dimensions

---

## 2. Executive Summary Page Layout

### 2.1 Page Structure (Top-Down Approach)

```
┌─────────────────────────────────────────────────────────┐
│  HEADER: "Leadtime Performance - Executive Summary"     │
│  Subtitle: "Last Updated: [Today]"                      │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│  SECTION 1: Key Performance Indicators (KPIs)            │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐│
│  │ KPI Card │  │ KPI Card │  │ KPI Card │  │ KPI Card ││
│  │ Total LT │  │ On-Time  │  │ Bottleneck│  │ Total Qty││
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘│
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│  SECTION 2: Current Performance vs Target              │
│  ┌────────────────────────────────────────────────────┐ │
│  │  Visual: Waterfall Chart hoặc Stacked Bar         │ │
│  │  Question: "Chúng ta đang đạt bao nhiêu % target?" │ │
│  │  Insight: Current vs Target comparison            │ │
│  │  Action: Focus vào giai đoạn nào cần cải thiện   │ │
│  └────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│  SECTION 3: Trend Analysis                              │
│  ┌──────────────────────┐  ┌──────────────────────┐    │
│  │  MoM Trend Chart    │  │  YoY Trend Chart     │    │
│  │  Question: "Xu hướng│  │  Question: "So với   │    │
│  │  tháng này như thế  │  │  năm trước, chúng ta │    │
│  │  nào?"              │  │  đang tốt hơn hay xấu │    │
│  │  Insight: MoM change│  │  hơn?"               │    │
│  │  Action: Identify   │  │  Insight: YoY change │    │
│  │  immediate issues   │  │  Action: Long-term   │    │
│  └──────────────────────┘  │  strategy           │    │
│                             └──────────────────────┘    │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│  SECTION 4: Bottleneck Analysis                         │
│  ┌────────────────────────────────────────────────────┐ │
│  │  Visual: Horizontal Bar Chart                     │ │
│  │  Question: "Giai đoạn nào đang là bottleneck?"   │ │
│  │  Insight: Stage với leadtime cao nhất            │ │
│  │  Action: Focus resources vào bottleneck stage     │ │
│  └────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│  SECTION 5: Alerts & Exceptions                         │
│  ┌────────────────────────────────────────────────────┐ │
│  │  Visual: Alert Cards (Traffic Light System)       │ │
│  │  Question: "Có vấn đề gì cần xử lý ngay không?"   │ │
│  │  Insight: Alert flags (high leadtime, low rate)   │ │
│  │  Action: Immediate action items                   │ │
│  └────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────┘
```

---

## 3. Detailed Visualizations với Question-Insight-Action

### 3.1 KPI Cards Section

**Lưu ý về KPI Visual trong Power BI**:
- KPI visual yêu cầu 3 fields: **Value**, **Target**, và **Trend axis**
- **Trend axis** phải là time dimension (date hoặc month) để hiển thị sparkline trend
- Sparkline sẽ tự động hiển thị trend line dựa trên historical data
- Có thể filter Trend axis để chỉ hiển thị period gần đây (ví dụ: Last 12 months)

**Cấu trúc KPI Card**:
- **Title**: Tiêu đề chính (tiếng Việt)
- **Subtitle**: Câu hỏi (Question) - giúp người dùng hiểu ngay mục đích
- **Value**: Giá trị hiện tại
- **Target**: Mục tiêu
- **Trend axis**: Trục thời gian cho sparkline
- **Status**: Dùng cho conditional formatting (background color, status icon)

#### KPI Card 1: Total Leadtime Current

**Visual**: **KPI** (KPI indicator visual)

**Tiêu đề (Title)**: 
- **Tiếng Việt**: "Leadtime Trung Bình"
- **English**: "Average Leadtime" (optional)

**Subtitle (Câu hỏi)**:
- **"Leadtime hiện tại của chúng ta là bao nhiêu ngày?"**
- Đặt ở **Subtitle** của KPI visual để người dùng hiểu ngay mục đích của card

**Fields**:
- **Value**: `total_leadtime_current`
- **Target**: `total_leadtime_target`
- **Trend axis**: `month_year` (hoặc `month_year_key`) - để hiển thị sparkline trend
- **Status**: `total_leadtime_status` (conditional formatting)

**Conditional Formatting với `total_leadtime_status`**:
- **Background color của card** (hoặc border color):
  - `On Track` → 🟢 Green (#00B050)
  - `At Risk` → 🟡 Yellow (#FFC000)
  - `Off Track` → 🔴 Red (#FF0000)
- **Status indicator icon** (traffic light):
  - Hiển thị icon tương ứng với status
  - Có thể dùng DAX measure để return icon symbol
- **Text color của value** (optional):
  - Có thể đổi màu value text dựa trên status

**Insight**:
- Hiển thị current leadtime vs target (15 ngày)
- Color coding dựa trên status:
  - 🟢 Green: On Track (≤ 14.25 ngày)
  - 🟡 Yellow: At Risk (14.25-15 ngày)
  - 🔴 Red: Off Track (> 15 ngày)

**Action**:
- Nếu Off Track → "Cần review ngay các giai đoạn bottleneck"
- Nếu At Risk → "Monitor closely, có thể cần intervention"
- Nếu On Track → "Maintain current performance"

**Formatting**:
- **Title**: Font size 14pt, Bold
- **Subtitle**: Font size 12pt, Italic (cho câu hỏi)
- **Value**: Font size 48pt, Bold
- **Target**: Show target line: Yes
- **Status indicator**: Show status icon: Yes (traffic light)
- **Conditional formatting**:
  - Card background color: Based on `total_leadtime_status`
  - Status icon: Based on `total_leadtime_status`
- **Trend axis settings**:
  - Show trend: Yes (sparkline)
  - Trend type: Line chart
  - Time period: Last 12 months (filter trên `month_year`)
  - Show trend value: Optional (có thể show MoM change)

---

#### KPI Card 2: On-Time Leadtime Rate

**Visual**: **KPI** (KPI indicator visual)

**Tiêu đề (Title)**: 
- **Tiếng Việt**: "Tỷ Lệ Sản Lượng Đúng Leadtime"
- **English**: "On-Time Leadtime Rate" (optional)

**Lưu ý quan trọng**: 
- Metric này đo tỷ lệ sản lượng có leadtime (plan → packing) ≤ target (15 ngày)
- **KHÔNG phải** tỷ lệ giao hàng đúng hạn (plan → invoice)
- Tên này phản ánh đúng logic tính toán: `po_weighted_avg_total_leadtime <= 15`

**Subtitle (Câu hỏi)**:
- **"Tỷ lệ sản lượng đạt leadtime target (≤15 ngày) là bao nhiêu %?"**
- Đặt ở **Subtitle** của KPI visual

**Fields**:
- **Value**: `on_time_delivery_rate_current` (tỷ lệ sản lượng có leadtime ≤ 15 ngày)
- **Target**: `on_time_delivery_rate_target` (85% = 0.85)
- **Trend axis**: `month_year` (hoặc `month_year_key`) - để hiển thị sparkline trend
- **Status**: `on_time_delivery_rate_status`

**Conditional Formatting với `on_time_delivery_rate_status`**:
- **Background color của card** (hoặc border color):
  - `On Track` → 🟢 Green (#00B050)
  - `At Risk` → 🟡 Yellow (#FFC000)
  - `Off Track` → 🔴 Red (#FF0000)
- **Status indicator icon** (traffic light):
  - Hiển thị icon tương ứng với status

**Insight**:
- Current rate vs target (85%)
- Color coding dựa trên status:
  - 🟢 Green: On Track (≥ 80.75%)
  - 🟡 Yellow: At Risk (68-80.75%)
  - 🔴 Red: Off Track (< 68%)

**Action**:
- Nếu Off Track → "Cần cải thiện leadtime để đạt target (giảm leadtime xuống ≤15 ngày)"
- Nếu At Risk → "Focus vào các orders có leadtime cao (>15 ngày)"
- Nếu On Track → "Duy trì leadtime ≤15 ngày cho phần lớn sản lượng"

**Formatting**:
- **Title**: Font size 14pt, Bold
- **Subtitle**: Font size 12pt, Italic (cho câu hỏi)
- **Value**: Show as percentage: Yes, Decimal places: 1, Font size 48pt
- **Target**: Show target line: Yes
- **Status indicator**: Show status icon: Yes (traffic light)
- **Conditional formatting**:
  - Card background color: Based on `on_time_delivery_rate_status`
  - Status icon: Based on `on_time_delivery_rate_status`
- **Trend axis settings**:
  - Show trend: Yes (sparkline)
  - Trend type: Line chart
  - Time period: Last 12 months (filter trên `month_year`)
  - Show trend value: Optional (có thể show MoM change)

---

#### KPI Card 3: Bottleneck Leadtime

**Visual**: **KPI** (KPI indicator visual)

**Tiêu đề (Title)**: 
- **Tiếng Việt**: "Leadtime Bottleneck"
- **English**: "Bottleneck Leadtime" (optional)

**Subtitle (Câu hỏi)**:
- **"Giai đoạn bottleneck có leadtime bao nhiêu ngày?"**
- Đặt ở **Subtitle** của KPI visual

**Fields**:
- **Value**: `bottleneck_leadtime`
- **Target**: Có thể set target cho từng stage (ví dụ: 5 ngày cho mỗi stage, tổng = 15 ngày)
- **Trend axis**: `month_year` (hoặc `month_year_key`) - để hiển thị sparkline trend
- **Status**: Có thể tạo DAX measure để tính status dựa trên `bottleneck_leadtime` vs target

**Question**:
> "Giai đoạn bottleneck có leadtime bao nhiêu ngày? Có đang cải thiện không?"

**Insight**:
- Leadtime của bottleneck stage (stage có leadtime cao nhất)
- Trend của bottleneck leadtime qua thời gian
- So sánh với target (nếu có)

**Action**:
- Nếu bottleneck leadtime cao → "Focus resources vào [bottleneck_stage] để giảm leadtime"
- Nếu bottleneck leadtime đang tăng → "Immediate action needed"
- Nếu bottleneck leadtime đang giảm → "Good progress, continue"

**Formatting**:
- **Title**: Font size 14pt, Bold
- **Subtitle**: Font size 12pt, Italic (cho câu hỏi)
- **Value**: Font size 48pt, Bold
- **Target**: Optional (có thể set target cho bottleneck)
- **Trend axis settings**:
  - Show trend: Yes (sparkline)
  - Trend type: Line chart
  - Time period: Last 12 months (filter trên `month_year`)
- **Conditional formatting**:
  - Card background color: Based on bottleneck leadtime (Red nếu > 10 ngày, Yellow nếu 5-10 ngày, Green nếu < 5 ngày)

**Lưu ý**: 
- KPI Card 1 và 2 đã có sẵn trend indicator (sparkline) và hiển thị tăng/giảm so với tháng trước
- Không cần KPI Card riêng cho trend vì đã được tích hợp sẵn trong KPI visual

---

#### KPI Card 4: F2L Leadtime (PO Level)

**Visual**: **KPI** (KPI indicator visual)

**Tiêu đề (Title)**: 
- **Tiếng Việt**: "Leadtime First to Last"
- **English**: "F2L Leadtime" (optional)

**Lưu ý quan trọng**: 
- **Card 1** hiển thị leadtime trung bình của **Bag** (weighted average)
- **Card 4** hiển thị leadtime **F2L (First to Last)** của **PO/Order** (từ bag đầu tiên đến bag cuối cùng)
- F2L leadtime phản ánh thời gian sản xuất toàn bộ order từ đầu đến cuối
- Đây là metric quan trọng để đánh giá hiệu suất ở cấp độ Order

**Subtitle (Câu hỏi)**:
- **"Leadtime F2L (từ bag đầu đến bag cuối) của PO là bao nhiêu ngày?"**
- Đặt ở **Subtitle** của KPI visual

**Fields**:
- **Value**: `f2l_leadtime_current` (weighted average F2L leadtime của các PO)
- **Target**: Có thể dùng cùng target với Card 1 (15 ngày) hoặc set target riêng cho F2L
- **Trend axis**: `month_year` (hoặc `month_year_key`) - để hiển thị sparkline trend
- **Status**: Có thể tạo DAX measure để tính status dựa trên `f2l_leadtime_current` vs target

**Question**:
> "Leadtime F2L (từ bag đầu đến bag cuối) của PO là bao nhiêu ngày? Có đang cải thiện không?"

**Insight**:
- F2L leadtime phản ánh thời gian sản xuất toàn bộ order
- So sánh với leadtime trung bình của Bag (Card 1) để hiểu variation
- Trend của F2L leadtime qua thời gian

**Action**:
- Nếu F2L leadtime cao → "Review quy trình sản xuất để giảm thời gian từ bag đầu đến bag cuối"
- Nếu F2L leadtime đang tăng → "Có thể do order size lớn hoặc bottleneck tại XSX"
- Nếu F2L leadtime đang giảm → "Good progress, continue optimization"

**Formatting**:
- **Title**: Font size 14pt, Bold
- **Subtitle**: Font size 12pt, Italic (cho câu hỏi)
- **Value**: Font size 48pt, Bold
- **Target**: Có thể dùng cùng target với Card 1 (15 ngày) hoặc set target riêng
- **Trend axis settings**:
  - Show trend: Yes (sparkline)
  - Trend type: Line chart
  - Time period: Last 12 months (filter trên `month_year`)
- **Conditional formatting**:
  - Card background color: Based on F2L leadtime vs target (tương tự Card 1)

**So sánh Card 1 vs Card 4**:
- **Card 1 (Total Leadtime Current)**: Leadtime trung bình của Bag (weighted average)
  - Phản ánh leadtime trung bình của từng bag riêng lẻ
  - Phù hợp để đánh giá hiệu suất sản xuất ở cấp độ Bag
- **Card 4 (F2L Leadtime Current)**: Leadtime F2L của PO (weighted average)
  - Phản ánh thời gian từ bag đầu đến bag cuối trong một order
  - Phù hợp để đánh giá hiệu suất sản xuất ở cấp độ Order
  - Thường cao hơn Card 1 vì bao gồm variation giữa các bags trong cùng order

**Lưu ý về KPI Cards**:
- **KPI Card 1, 2, 3, 4** đã có sẵn **trend indicator (sparkline)** và tự động hiển thị **tăng/giảm so với tháng trước**
- Không cần KPI Card riêng cho trend vì đã được tích hợp sẵn trong KPI visual
- KPI visual tự động hiển thị:
  - Sparkline trend (nếu có Trend axis)
  - Change indicator (↑/↓) so với period trước
  - Change value (số ngày hoặc % thay đổi)

---

### 3.2 Current Performance vs Target Section

#### Visual: Waterfall Chart - Leadtime Breakdown

**Visual**: **Waterfall Chart**

**Fields**:
- **Category**: Stage names (Plan, TSX, XSX, Packing)
- **Y-axis**: Leadtime (days)
- **Breakdown**: `avg_plan_leadtime`, `avg_tsx_leadtime`, `avg_xsx_leadtime`, `avg_packing_leadtime`
- **Target Line**: 15 days (reference line)

**Question**:
> "Tổng leadtime được phân bổ như thế nào giữa các giai đoạn? Giai đoạn nào đóng góp nhiều nhất?"

**Insight**:
- Breakdown của total leadtime theo stages
- So sánh với target (15 ngày)
- Identify stage có contribution lớn nhất

**Action**:
- "Nếu XSX là bottleneck → Focus vào xưởng sản xuất"
- "Nếu TSX là bottleneck → Review tiền sản xuất process"
- "Nếu Plan là bottleneck → Review planning process"

**Formatting**:
- Show data labels: Yes
- Show target line: Yes
- Color coding: Red nếu > target, Green nếu ≤ target

---

### 3.3 Trend Analysis Section

#### Visual 1: Month-over-Month Trend

**Visual**: **Line Chart**

**Fields**:
- **X-axis**: `month_year` (Last 12 months)
- **Y-axis**: `total_leadtime_current`
- **Secondary Y-axis**: `total_leadtime_target` (reference line)
- **Data labels**: `total_leadtime_mom` (change value)

**Question**:
> "Leadtime đã thay đổi như thế nào trong 12 tháng qua? Có xu hướng cải thiện hay xấu đi?"

**Insight**:
- Trend line cho thấy direction (improving/declining)
- MoM change values cho thấy volatility
- So sánh với target line

**Action**:
- Nếu trend declining → "Cần immediate action để reverse trend"
- Nếu trend improving → "Continue current practices"
- Nếu volatile → "Investigate causes of volatility"

**Formatting**:
- Show markers: Yes
- Show data labels: Yes (cho MoM change)
- Color: Blue cho current, Red cho target

---

#### Visual 2: Year-over-Year Comparison

**Visual**: **Clustered Column Chart**

**Fields**:
- **X-axis**: `month_year` (Last 12 months)
- **Y-axis**: `total_leadtime_current`
- **Comparison**: `total_leadtime_last_year` (same period last year)
- **Change**: `total_leadtime_yoy` (absolute change)

**Question**:
> "So với cùng kỳ năm trước, leadtime của chúng ta đang tốt hơn hay xấu hơn?"

**Insight**:
- Side-by-side comparison: Current year vs Last year
- YoY change (absolute): +X ngày hoặc -X ngày
- Identify months có improvement hoặc degradation

**Action**:
- Nếu YoY positive (tăng) → "Cần investigate seasonal factors hoặc process changes"
- Nếu YoY negative (giảm) → "Good progress, maintain"
- Nếu volatile → "Review seasonal patterns"

**Formatting**:
- Show data labels: Yes (YoY change)
- Color: Blue cho current year, Gray cho last year

---

### 3.4 Bottleneck Analysis Section

#### Visual: Horizontal Bar Chart - Stage Leadtimes

**Visual**: **Horizontal Bar Chart**

**Fields**:
- **Y-axis**: Stage names (Plan, TSX, XSX, Packing, WIP)
- **X-axis**: Leadtime (days)
- **Values**: `avg_plan_leadtime`, `avg_tsx_leadtime`, `avg_xsx_leadtime`, `avg_packing_leadtime`
- **Highlight**: `bottleneck_stage` (conditional formatting)

**Question**:
> "Giai đoạn nào đang có leadtime cao nhất? Đây có phải là bottleneck không?"

**Insight**:
- Stage có leadtime cao nhất = bottleneck
- So sánh leadtime giữa các stages
- Identify gap giữa bottleneck và các stages khác

**Action**:
- "Focus improvement efforts vào [bottleneck_stage]"
- "Review process và identify optimization opportunities"
- "Allocate resources để reduce bottleneck leadtime"

**Formatting**:
- Sort by: Leadtime (descending)
- Highlight bottleneck: Yes (different color)
- Show data labels: Yes

---

#### Visual: Bottleneck Change Over Time

**Visual**: **Line Chart**

**Fields**:
- **X-axis**: `month_year` (Last 12 months)
- **Y-axis**: `bottleneck_leadtime`
- **Category**: `bottleneck_stage` (different lines)
- **Change**: `bottleneck_change_mom`

**Question**:
> "Bottleneck có thay đổi giữa các giai đoạn không? Leadtime của bottleneck có cải thiện không?"

**Insight**:
- Bottleneck stage có thể thay đổi theo thời gian
- Bottleneck leadtime trend (improving/declining)
- Identify khi nào bottleneck shift giữa stages

**Action**:
- Nếu bottleneck shift → "Review process changes ở stage mới"
- Nếu bottleneck leadtime tăng → "Immediate action needed"
- Nếu bottleneck leadtime giảm → "Good progress"

**Formatting**:
- Show markers: Yes
- Color: Red/Orange cho XSX (bottleneck)
- Highlight current month: Yes
- Show data labels: Yes (cho XSX leadtime)

---

#### Alternative Visual: Stacked Area Chart - Stage Leadtime Breakdown

**Visual**: **Stacked Area Chart**

**Fields**:
- **X-axis**: `month_year` (Last 12 months)
- **Y-axis**: Leadtime (days)
- **Breakdown**: `avg_plan_leadtime`, `avg_tsx_leadtime`, `avg_xsx_leadtime`, `avg_packing_leadtime`
- **Total**: `total_leadtime_current` (reference line)

**Question**:
> "Leadtime tổng được phân bổ như thế nào giữa các giai đoạn? XSX đóng góp bao nhiêu?"

**Insight**:
- Breakdown của total leadtime theo stages
- XSX contribution (thường chiếm 50-60% của total leadtime)
- So sánh contribution của các stages

**Action**:
- "Focus vào XSX để giảm total leadtime (XSX chiếm phần lớn)"
- "Review Plan và Packing nếu contribution cao bất thường"

**Formatting**:
- Show data labels: Yes (cho XSX contribution)
- Color: XSX = Red/Orange (bottleneck), other stages = different colors
- Show total line: Yes

---

### 3.5 Alerts & Exceptions Section

#### Visual: Alert Cards (Traffic Light System)

**Visual**: **Card** với conditional formatting

**Fields**:
- **Alert 1**: `alert_high_leadtime` (TRUE/FALSE)
- **Alert 2**: `alert_low_on_time_rate` (TRUE/FALSE)
- **Alert 3**: `alert_bottleneck_change` (TRUE/FALSE)

**Question**:
> "Có vấn đề gì cần xử lý ngay không?"

**Insight**:
- High leadtime alert: `total_leadtime_current > 20 days`
- Low on-time rate alert: `on_time_delivery_rate_current < 80%`
- Bottleneck change alert: `bottleneck_change_mom > 2 days`

**Action**:
- **High Leadtime**: "Immediate review of all stages, focus on bottleneck"
- **Low On-Time Rate**: "Review orders with high leadtime, identify root causes"
- **Bottleneck Change**: "Investigate process changes at [bottleneck_stage]"

**Formatting**:
- Traffic light system:
  - 🟢 Green: No alert (FALSE)
  - 🔴 Red: Alert (TRUE)
- Show alert message: Yes
- Click-through: Link to detailed analysis page

---

## 4. Conditional Formatting Setup

### 4.1 Conditional Formatting cho KPI Card Background

**Cách setup trong Power BI**:

1. **Chọn KPI visual** → Format pane
2. **Visual** → **Conditional formatting** → **Background color**
3. **Format style**: **Field value**
4. **What field should we base this on?**: Chọn `total_leadtime_status`
5. **Rules**:
   - **Rule 1**: If `total_leadtime_status` = "On Track" → Color: `#00B050` (Green)
   - **Rule 2**: If `total_leadtime_status` = "At Risk" → Color: `#FFC000` (Yellow)
   - **Rule 3**: If `total_leadtime_status` = "Off Track" → Color: `#FF0000` (Red)

**Hoặc dùng DAX Measure** (nếu cần logic phức tạp hơn):

```dax
Leadtime Status Color = 
SWITCH(
    VALUES(khsx_fact_leadtime_executive_summary[total_leadtime_status]),
    "On Track", "#00B050",  // Green
    "At Risk", "#FFC000",  // Yellow
    "Off Track", "#FF0000", // Red
    "#808080"  // Gray (default)
)
```

### 4.2 Conditional Formatting cho Status Icon

**Cách setup**:

1. **Format pane** → **Visual** → **Conditional formatting** → **Status icon**
2. **Format style**: **Field value**
3. **What field should we base this on?**: Chọn `total_leadtime_status`
4. **Rules**:
   - **Rule 1**: If `total_leadtime_status` = "On Track" → Icon: ✅ (hoặc Green circle)
   - **Rule 2**: If `total_leadtime_status` = "At Risk" → Icon: ⚠️ (hoặc Yellow circle)
   - **Rule 3**: If `total_leadtime_status` = "Off Track" → Icon: ❌ (hoặc Red circle)

**Lưu ý**: Power BI KPI visual có sẵn status indicator, có thể dùng trực tiếp field `total_leadtime_status` để tự động hiển thị icon tương ứng.

---

## 5. DAX Measures (nếu cần)

### Measure 1: Leadtime Status Color (cho conditional formatting)

```dax
Leadtime Status Color = 
SWITCH(
    VALUES(khsx_fact_leadtime_executive_summary[total_leadtime_status]),
    "On Track", "#00B050",  // Green
    "At Risk", "#FFC000",  // Yellow
    "Off Track", "#FF0000", // Red
    "#808080"  // Gray (default)
)
```

### Measure 2: Trend Arrow

```dax
Trend Arrow = 
SWITCH(
    VALUES(khsx_fact_leadtime_executive_summary[total_leadtime_trend]),
    "Improving", "↓",  // Down arrow (good for leadtime)
    "Declining", "↑", // Up arrow (bad for leadtime)
    "Stable", "→",    // Right arrow
    ""
)
```

### Measure 3: Alert Count

```dax
Total Alerts = 
SUMX(
    khsx_fact_leadtime_executive_summary,
    IF(
        [alert_high_leadtime] || [alert_low_on_time_rate] || [alert_bottleneck_change],
        1,
        0
    )
)
```

---

## 6. Configuration Parameters Section

### 6.1 Mục đích

Hiển thị các tham số cấu hình (configuration parameters) và business rules được sử dụng trong dashboard để người dùng hiểu rõ:
- Target values (mục tiêu)
- Logic rules (quy tắc xử lý)
- Thresholds (ngưỡng) cho status classification

### 6.2 Visual: Configuration Parameters Table

**Visual**: **Table** hoặc **Card** (tùy theo số lượng parameters)

**Vị trí**: 
- Có thể đặt ở **Header** (góc trên bên phải)
- Hoặc **Footer** (góc dưới bên phải)
- Hoặc **Sidebar** (nếu có)
- Hoặc **Tooltip** (khi hover vào KPI cards)

**Fields**:

#### Option 1: Table Visual (nếu có nhiều parameters)

| Parameter | Value | Description |
|-----------|-------|-------------|
| `total_leadtime_target` | 15 ngày | Mục tiêu leadtime tổng (plan → packing) |
| `on_time_delivery_rate_target` | 85% (0.85) | Mục tiêu tỷ lệ sản lượng đạt leadtime ≤ 15 ngày |
| `total_leadtime_on_track_threshold` | ≤ 14.25 ngày (95% of target) | Ngưỡng "On Track" cho leadtime |
| `total_leadtime_at_risk_threshold` | 14.25 - 15 ngày (95-100% of target) | Ngưỡng "At Risk" cho leadtime |
| `total_leadtime_off_track_threshold` | > 15 ngày (>100% of target) | Ngưỡng "Off Track" cho leadtime |
| `on_time_rate_on_track_threshold` | ≥ 80.75% (95% of target) | Ngưỡng "On Track" cho on-time rate |
| `on_time_rate_at_risk_threshold` | 68% - 80.75% (80-95% of target) | Ngưỡng "At Risk" cho on-time rate |
| `on_time_rate_off_track_threshold` | < 68% (<80% of target) | Ngưỡng "Off Track" cho on-time rate |
| `alert_high_leadtime_threshold` | > 20 ngày | Ngưỡng cảnh báo leadtime cao |
| `alert_low_on_time_rate_threshold` | < 80% (0.80) | Ngưỡng cảnh báo tỷ lệ on-time thấp |
| `alert_bottleneck_change_threshold` | > 2 ngày | Ngưỡng cảnh báo thay đổi bottleneck |

#### Option 2: Card Visuals (nếu muốn compact)

**Card 1: Leadtime Target & Rules**
- **Title**: "Leadtime Target & Rules"
- **Content**: 
  - Target: 15 ngày
  - On Track: ≤ 14.25 ngày (95% of target)
  - At Risk: 14.25 - 15 ngày (95-100% of target)
  - Off Track: > 15 ngày (>100% of target)

**Card 2: On-Time Rate Target & Rules**
- **Title**: "On-Time Rate Target & Rules"
- **Content**:
  - Target: 85% (0.85)
  - On Track: ≥ 80.75% (95% of target)
  - At Risk: 68% - 80.75% (80-95% of target)
  - Off Track: < 68% (<80% of target)

**Card 3: Alert Thresholds**
- **Title**: "Alert Thresholds"
- **Content**:
  - High Leadtime Alert: > 20 ngày
  - Low On-Time Rate Alert: < 80%
  - Bottleneck Change Alert: > 2 ngày

#### Option 3: DAX Measures (Dynamic Configuration)

Tạo các DAX measures để hiển thị configuration parameters động:

```dax
// Configuration: Leadtime Target
Config Leadtime Target = 15.0

// Configuration: On-Time Rate Target
Config On-Time Rate Target = 0.85

// Configuration: Leadtime On Track Threshold
Config Leadtime On Track = 15.0 * 0.95  // 14.25 ngày

// Configuration: Leadtime At Risk Threshold
Config Leadtime At Risk = 15.0  // 15 ngày

// Configuration: On-Time Rate On Track Threshold
Config On-Time Rate On Track = 0.85 * 0.95  // 80.75%

// Configuration: On-Time Rate At Risk Threshold
Config On-Time Rate At Risk = 0.85 * 0.80  // 68%

// Configuration: Alert High Leadtime Threshold
Config Alert High Leadtime = 20.0

// Configuration: Alert Low On-Time Rate Threshold
Config Alert Low On-Time Rate = 0.80

// Configuration: Alert Bottleneck Change Threshold
Config Alert Bottleneck Change = 2.0
```

**Sử dụng trong Table Visual**:

| Parameter | Value | Description |
|-----------|-------|-------------|
| Leadtime Target | `[Config Leadtime Target]` | Mục tiêu leadtime tổng |
| On-Time Rate Target | `[Config On-Time Rate Target]` | Mục tiêu tỷ lệ on-time |
| Leadtime On Track | `[Config Leadtime On Track]` | Ngưỡng "On Track" |
| Leadtime At Risk | `[Config Leadtime At Risk]` | Ngưỡng "At Risk" |
| ... | ... | ... |

### 6.3 Formatting

**Table Visual**:
- **Font size**: 10-12pt (compact)
- **Header**: Bold, background color (light gray)
- **Rows**: Alternating colors (zebra striping)
- **Alignment**: Left cho Parameter, Right cho Value
- **Width**: Compact, có thể đặt ở sidebar

**Card Visuals**:
- **Font size**: 10-12pt
- **Title**: Bold, 14pt
- **Content**: Bullet points hoặc formatted text
- **Background**: Light gray hoặc white
- **Border**: Thin border để tách biệt

### 6.4 Best Practices

1. **Placement**: 
   - Đặt ở vị trí không chiếm quá nhiều không gian (sidebar, footer, hoặc tooltip)
   - Có thể collapse/expand nếu cần

2. **Visibility**:
   - Có thể ẩn/hiện bằng button toggle
   - Hoặc hiển thị trong tooltip khi hover vào KPI cards

3. **Maintenance**:
   - Nếu dùng DAX measures, dễ dàng update configuration
   - Nếu hardcode trong table, cần update manual khi thay đổi rules

4. **Documentation**:
   - Thêm description rõ ràng cho mỗi parameter
   - Giải thích logic rule (ví dụ: "95% of target" = "On Track")

### 6.5 Example Implementation

**Visual**: **Table** (compact, đặt ở góc dưới bên phải)

```
┌─────────────────────────────────────────────┐
│ Configuration Parameters                    │
├─────────────────────┬───────┬───────────────┤
│ Parameter           │ Value │ Description   │
├─────────────────────┼───────┼───────────────┤
│ Leadtime Target     │ 15    │ Target (days) │
│ On Track Threshold  │ ≤14.25│ 95% of target│
│ At Risk Threshold   │ 14.25-│ 95-100% target│
│                     │ 15    │               │
│ Off Track Threshold │ >15   │ >100% target  │
│ On-Time Rate Target │ 85%   │ Target (%)    │
│ On Track Threshold  │ ≥80.75│ 95% of target│
│ At Risk Threshold   │ 68-   │ 80-95% target │
│                     │ 80.75 │               │
│ Off Track Threshold │ <68%  │ <80% of target│
│ High Leadtime Alert │ >20   │ Alert (days)  │
│ Low On-Time Alert   │ <80%  │ Alert (%)     │
└─────────────────────┴───────┴───────────────┘
```

---

## 7. Best Practices

### 5.1 Color Coding

- **Green**: On Track, Good performance, Improving
- **Yellow**: At Risk, Warning, Stable
- **Red**: Off Track, Critical, Declining
- **Blue**: Current values, Primary metrics
- **Gray**: Reference values, Historical data

### 5.2 Data Labels

- Always show data labels cho KPI cards
- Show change values (MoM, YoY) trên trend charts
- Show percentages cho on-time rate
- Show units (days, %) cho clarity

### 5.3 Interactivity

- Enable cross-filtering giữa visuals
- Add drill-through từ Executive Summary → Detailed Analysis
- Add tooltips với additional context

### 5.4 Performance

- Use DirectQuery nếu data lớn
- Use Import mode nếu data nhỏ (< 1M rows)
- Optimize relationships để improve query performance

---

## 8. Testing Checklist

- [ ] All KPI cards hiển thị đúng values
- [ ] Status colors đúng (Green/Yellow/Red)
- [ ] Trend indicators đúng direction
- [ ] Alerts trigger đúng conditions
- [ ] Charts update khi filter
- [ ] Data labels hiển thị đúng
- [ ] Tooltips có thông tin hữu ích
- [ ] Drill-through hoạt động
- [ ] Mobile layout responsive

---

## 9. Next Steps

1. **Create Detailed Analysis Page**: Drill-down từ Executive Summary
2. **Create Operational Dashboard**: Real-time monitoring
3. **Add Forecast/Prediction**: ML-based forecasting
4. **Add Customer Segmentation**: Analysis by customer
5. **Add LOP Analysis**: Analysis by tuổi vàng

---

## 10. Executive Summary Narrative (Câu chuyện dữ liệu cho CEO)

### 9.1 Summary Template (Template cho Power BI)

**Đoạn Summary ngắn gọn** (có thể đặt ở Header hoặc Text Box trên dashboard):

---

**"Trong tháng [month_year], leadtime trung bình của chúng ta là [total_leadtime_current] ngày, [total_leadtime_status_text] so với target [total_leadtime_target] ngày. Tỷ lệ giao hàng đúng hạn đạt [on_time_delivery_rate_current]%, [on_time_delivery_rate_status_text] so với target [on_time_delivery_rate_target]%.**

**So với tháng trước, leadtime [total_leadtime_trend_text] [total_leadtime_mom] ngày ([total_leadtime_mom_direction]). So với cùng kỳ năm trước, chúng ta [total_leadtime_yoy_direction] [total_leadtime_yoy] ngày ([total_leadtime_yoy_pct]%).**

**Giai đoạn [bottleneck_stage] đang là bottleneck với leadtime [bottleneck_leadtime] ngày, [bottleneck_change_mom_direction] [bottleneck_change_mom] ngày so với tháng trước. [alert_summary]**

**[action_recommendation]"**

---

### 9.2 Biến (Variables) cần thay thế trong Power BI

**Các biến cần tạo DAX measures hoặc calculated columns**:

| Biến | DAX Measure/Field | Giá trị mẫu |
|------|-------------------|-------------|
| `[month_year]` | `MAX(khsx_fact_leadtime_executive_summary[month_year])` | "2024-01" |
| `[total_leadtime_current]` | `MAX(khsx_fact_leadtime_executive_summary[total_leadtime_current])` | 15.2 |
| `[total_leadtime_status_text]` | DAX measure (dựa trên status) | "đang Off Track" |
| `[total_leadtime_target]` | `MAX(khsx_fact_leadtime_executive_summary[total_leadtime_target])` | 15.0 |
| `[on_time_delivery_rate_current]` | `MAX(khsx_fact_leadtime_executive_summary[on_time_delivery_rate_current]) * 100` | 82.5 |
| `[on_time_delivery_rate_status_text]` | DAX measure (dựa trên status) | "đang At Risk" |
| `[on_time_delivery_rate_target]` | `MAX(khsx_fact_leadtime_executive_summary[on_time_delivery_rate_target]) * 100` | 85.0 |
| `[total_leadtime_trend_text]` | DAX measure (dựa trên trend) | "tăng" / "giảm" / "ổn định" |
| `[total_leadtime_mom]` | `MAX(khsx_fact_leadtime_executive_summary[total_leadtime_mom])` | +1.5 |
| `[total_leadtime_mom_direction]` | DAX measure (dựa trên mom) | "tăng so với tháng trước" |
| `[total_leadtime_yoy_direction]` | DAX measure (dựa trên yoy) | "tăng" / "giảm" |
| `[total_leadtime_yoy]` | `ABS(MAX(khsx_fact_leadtime_executive_summary[total_leadtime_yoy]))` | 2.3 |
| `[total_leadtime_yoy_pct]` | `MAX(khsx_fact_leadtime_executive_summary[total_leadtime_yoy_pct])` | +15.2 |
| `[bottleneck_stage]` | `MAX(khsx_fact_leadtime_executive_summary[bottleneck_stage])` | "XSX" |
| `[bottleneck_leadtime]` | `MAX(khsx_fact_leadtime_executive_summary[bottleneck_leadtime])` | 8.5 |
| `[bottleneck_change_mom_direction]` | DAX measure (dựa trên change) | "tăng" / "giảm" |
| `[bottleneck_change_mom]` | `ABS(MAX(khsx_fact_leadtime_executive_summary[bottleneck_change_mom]))` | 1.2 |
| `[alert_summary]` | DAX measure (tổng hợp alerts) | "Cảnh báo: Leadtime cao (>20 ngày)" |
| `[action_recommendation]` | DAX measure (dựa trên status và alerts) | "Hành động: Focus vào XSX để giảm leadtime" |

### 9.3 DAX Measures mẫu cho các biến text

#### Measure: Total Leadtime Status Text
```dax
Total Leadtime Status Text = 
VAR CurrentStatus = MAX(khsx_fact_leadtime_executive_summary[total_leadtime_status])
RETURN
SWITCH(
    CurrentStatus,
    "On Track", "đang On Track",
    "At Risk", "đang At Risk",
    "Off Track", "đang Off Track",
    ""
)
```

#### Measure: Total Leadtime Trend Text
```dax
Total Leadtime Trend Text = 
VAR CurrentTrend = MAX(khsx_fact_leadtime_executive_summary[total_leadtime_trend])
RETURN
SWITCH(
    CurrentTrend,
    "Improving", "giảm",
    "Declining", "tăng",
    "Stable", "ổn định",
    ""
)
```

#### Measure: Total Leadtime MoM Direction
```dax
Total Leadtime MoM Direction = 
VAR MoMValue = MAX(khsx_fact_leadtime_executive_summary[total_leadtime_mom])
RETURN
IF(
    MoMValue > 0, "tăng so với tháng trước",
    IF(MoMValue < 0, "giảm so với tháng trước", "không thay đổi so với tháng trước")
)
```

#### Measure: Alert Summary
```dax
Alert Summary = 
VAR SelectedMonths = COUNTROWS(VALUES(khsx_fact_leadtime_executive_summary[month_year]))
VAR HighLeadtime = SELECTEDVALUE(khsx_fact_leadtime_executive_summary[alert_high_leadtime], FALSE)
VAR LowOnTime = SELECTEDVALUE(khsx_fact_leadtime_executive_summary[alert_low_on_time_rate], FALSE)
VAR BottleneckChange = SELECTEDVALUE(khsx_fact_leadtime_executive_summary[alert_bottleneck_change], FALSE)
RETURN
IF(
    SelectedMonths = 0,
    "Vui lòng chọn tháng để xem cảnh báo.",
    IF(
        SelectedMonths > 1,
        "Vui lòng chọn một tháng để xem cảnh báo chi tiết.",
        IF(
            HighLeadtime, "Cảnh báo: Leadtime cao (>20 ngày). ",
            ""
        ) &
        IF(
            LowOnTime, "Cảnh báo: Tỷ lệ giao hàng đúng hạn thấp (<80%). ",
            ""
        ) &
        IF(
            BottleneckChange, "Cảnh báo: Bottleneck thay đổi đáng kể (>2 ngày). ",
            ""
        ) &
        IF(
            NOT(HighLeadtime) && NOT(LowOnTime) && NOT(BottleneckChange),
            "Không có cảnh báo.",
            ""
        )
    )
)
```

**Lưu ý**: 
- Khi có `month_year` slicer filter, `SELECTEDVALUE()` sẽ trả về giá trị của tháng được chọn
- Nếu chọn tháng trong quá khứ → trả về giá trị của tháng đó (đúng như mong muốn)
- Nếu chọn nhiều tháng → hiển thị message yêu cầu chọn một tháng
- Nếu không chọn tháng nào → hiển thị message yêu cầu chọn tháng

#### Measure: Action Recommendation
```dax
Action Recommendation = 
VAR SelectedMonths = COUNTROWS(VALUES(khsx_fact_leadtime_executive_summary[month_year]))
VAR Status = SELECTEDVALUE(khsx_fact_leadtime_executive_summary[total_leadtime_status], "")
VAR BottleneckStage = SELECTEDVALUE(khsx_fact_leadtime_executive_summary[bottleneck_stage], "")
VAR HighLeadtime = SELECTEDVALUE(khsx_fact_leadtime_executive_summary[alert_high_leadtime], FALSE)
RETURN
IF(
    SelectedMonths = 0,
    "Vui lòng chọn tháng để xem khuyến nghị hành động.",
    IF(
        SelectedMonths > 1,
        "Vui lòng chọn một tháng để xem khuyến nghị hành động chi tiết.",
        IF(
            Status = "Off Track" || HighLeadtime,
            "Hành động: Cần review ngay các giai đoạn bottleneck, focus vào " & BottleneckStage & " để giảm leadtime.",
            IF(
                Status = "At Risk",
                "Hành động: Theo dõi chặt chẽ, có thể cần can thiệp để đạt được mục tiêu.",
                "Hành động: Duy trì hiệu suất hiện tại, tiếp tục áp dụng các phương pháp tốt nhất."
            )
        )
    )
)
```

**Lưu ý**: 
- Khi có `month_year` slicer filter, measure sẽ trả về khuyến nghị hành động cho tháng được chọn
- Nếu chọn tháng trong quá khứ → trả về khuyến nghị cho tháng đó (có thể là historical insight)
- Nếu chọn nhiều tháng → hiển thị message yêu cầu chọn một tháng

---

#### Alternative: Measures luôn lấy tháng mới nhất (Latest Month)

**Nếu bạn muốn luôn hiển thị dữ liệu của tháng mới nhất bất kể slicer filter**, dùng các measures sau:

```dax
// Alert Summary - Latest Month
Alert Summary Latest = 
VAR LatestMonth = CALCULATE(
    MAX(khsx_fact_leadtime_executive_summary[month_year_key]),
    ALLSELECTED(khsx_fact_leadtime_executive_summary)
)
VAR HighLeadtime = CALCULATE(
    SELECTEDVALUE(khsx_fact_leadtime_executive_summary[alert_high_leadtime], FALSE),
    FILTER(
        ALL(khsx_fact_leadtime_executive_summary),
        khsx_fact_leadtime_executive_summary[month_year_key] = LatestMonth
    )
)
VAR LowOnTime = CALCULATE(
    SELECTEDVALUE(khsx_fact_leadtime_executive_summary[alert_low_on_time_rate], FALSE),
    FILTER(
        ALL(khsx_fact_leadtime_executive_summary),
        khsx_fact_leadtime_executive_summary[month_year_key] = LatestMonth
    )
)
VAR BottleneckChange = CALCULATE(
    SELECTEDVALUE(khsx_fact_leadtime_executive_summary[alert_bottleneck_change], FALSE),
    FILTER(
        ALL(khsx_fact_leadtime_executive_summary),
        khsx_fact_leadtime_executive_summary[month_year_key] = LatestMonth
    )
)
RETURN
IF(
    HighLeadtime, "Cảnh báo: Leadtime cao (>20 ngày). ",
    ""
) &
IF(
    LowOnTime, "Cảnh báo: Tỷ lệ giao hàng đúng hạn thấp (<80%). ",
    ""
) &
IF(
    BottleneckChange, "Cảnh báo: Bottleneck thay đổi đáng kể (>2 ngày). ",
    ""
) &
IF(
    NOT(HighLeadtime) && NOT(LowOnTime) && NOT(BottleneckChange),
    "Không có cảnh báo.",
    ""
)
```

```dax
// Action Recommendation - Latest Month
Action Recommendation Latest = 
VAR LatestMonth = CALCULATE(
    MAX(khsx_fact_leadtime_executive_summary[month_year_key]),
    ALLSELECTED(khsx_fact_leadtime_executive_summary)
)
VAR Status = CALCULATE(
    SELECTEDVALUE(khsx_fact_leadtime_executive_summary[total_leadtime_status], ""),
    FILTER(
        ALL(khsx_fact_leadtime_executive_summary),
        khsx_fact_leadtime_executive_summary[month_year_key] = LatestMonth
    )
)
VAR BottleneckStage = CALCULATE(
    SELECTEDVALUE(khsx_fact_leadtime_executive_summary[bottleneck_stage], ""),
    FILTER(
        ALL(khsx_fact_leadtime_executive_summary),
        khsx_fact_leadtime_executive_summary[month_year_key] = LatestMonth
    )
)
VAR HighLeadtime = CALCULATE(
    SELECTEDVALUE(khsx_fact_leadtime_executive_summary[alert_high_leadtime], FALSE),
    FILTER(
        ALL(khsx_fact_leadtime_executive_summary),
        khsx_fact_leadtime_executive_summary[month_year_key] = LatestMonth
    )
)
RETURN
IF(
    Status = "Off Track" || HighLeadtime,
    "Hành động: Cần review ngay các giai đoạn bottleneck, focus vào " & BottleneckStage & " để giảm leadtime.",
    IF(
        Status = "At Risk",
        "Hành động: Theo dõi chặt chẽ, có thể cần can thiệp để đạt được mục tiêu.",
        "Hành động: Duy trì hiệu suất hiện tại, tiếp tục áp dụng các phương pháp tốt nhất."
    )
)
```

**So sánh 2 approaches**:

| Approach | Khi có slicer filter | Khi không có filter |
|----------|---------------------|-------------------|
| **SELECTEDVALUE()** (measures trên) | Trả về giá trị của tháng được chọn | Trả về giá trị của tháng mới nhất (nếu có) |
| **Latest Month** (measures dưới) | Luôn trả về giá trị của tháng mới nhất | Trả về giá trị của tháng mới nhất |

**Khuyến nghị**:
- Dùng **SELECTEDVALUE()** nếu muốn user có thể xem historical data khi chọn tháng trong quá khứ
- Dùng **Latest Month** nếu muốn luôn hiển thị thông tin mới nhất (phù hợp cho Executive Summary)

---

### 9.4 Ví dụ Output (với số liệu thực tế)

**"Trong tháng 2024-01, leadtime trung bình của chúng ta là 15.2 ngày, đang Off Track so với target 15.0 ngày. Tỷ lệ giao hàng đúng hạn đạt 82.5%, đang At Risk so với target 85.0%.**

**So với tháng trước, leadtime tăng 1.5 ngày (tăng so với tháng trước). So với cùng kỳ năm trước, chúng ta tăng 2.3 ngày (+15.2%).**

**Giai đoạn XSX đang là bottleneck với leadtime 8.5 ngày, tăng 1.2 ngày so với tháng trước. Cảnh báo: Leadtime cao (>20 ngày). Cảnh báo: Tỷ lệ giao hàng đúng hạn thấp (<80%).**

**Hành động: Cần review ngay các giai đoạn bottleneck, focus vào XSX để giảm leadtime."**

---

## 11. Example Questions for Stakeholders

Khi present dashboard, luôn bắt đầu với questions:

1. **"Leadtime hiện tại của chúng ta là bao nhiêu?"**
   → Show KPI Card 1

2. **"Chúng ta có đạt target không?"**
   → Show Status và Waterfall Chart

3. **"Xu hướng như thế nào?"**
   → Show MoM và YoY Trend Charts

4. **"Bottleneck ở đâu?"**
   → Show Bottleneck Analysis

5. **"Có vấn đề gì cần xử lý ngay không?"**
   → Show Alerts Section

Mỗi question → Insight → Action rõ ràng!
