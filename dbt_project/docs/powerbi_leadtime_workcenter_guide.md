# Power BI Dashboard Guide: Workcenter-Level Leadtime Analysis

## Framework: Question - Insight - Action

Document này hướng dẫn tạo Workcenter-Level Leadtime Analysis dashboard trong Power BI, áp dụng framework **Question - Insight - Action** để phân tích leadtime ở cấp độ công đoạn chi tiết (workcenter/process step).

---

## 1. Overview

### 1.1 Mục đích

Dashboard này bổ sung cho Executive Summary bằng cách cung cấp phân tích chi tiết ở cấp độ công đoạn (workcenter), giúp:
- Xác định chính xác công đoạn nào đang bottleneck
- So sánh leadtime giữa các công đoạn trong cùng nhóm (ví dụ: các công đoạn trong XSX)
- Identify improvement opportunities ở từng công đoạn cụ thể
- Hỗ trợ quyết định phân bổ nguồn lực

### 1.2 Đơn vị Leadtime

Model cung cấp **cả 2 đơn vị** (hours và days) để linh hoạt:
- **Hours**: Phù hợp cho công đoạn ngắn (< 1 ngày), cần precision cao
- **Days**: Phù hợp cho công đoạn dài (> 1 ngày), dễ so sánh với stage-level leadtime

**Khuyến nghị**:
- Dùng **Hours** cho công đoạn: Filling, Polish, Setting, Wax setting
- Dùng **Days** cho công đoạn: Casting, Complex Assembly, hoặc khi so sánh với stage-level metrics

---

## 2. Setup & Relationships

### 2.1 Import Models vào Power BI

1. **Get Data** → **PostgreSQL database**
2. Import các tables sau:
   - `khsx_fact_leadtime_workcenter` (Primary table - base level)
   - `khsx_fact_leadtime_workcenter_agg` (Optional - pre-aggregated for performance)
   - `khsx_dim_date` (Time dimension)
   - `khsx_dim_customer` (Customer dimension - optional)
   - `khsx_fact_leadtime_order` (Optional, cho drill-down)

### 2.2 Setup Relationships

```
khsx_dim_date[date_key] (1) → khsx_fact_leadtime_workcenter[date_in_key] (*)
khsx_dim_date[date_key] (1) → khsx_fact_leadtime_workcenter[date_out_key] (*)
khsx_dim_date[date_key] (1) → khsx_fact_leadtime_workcenter[workcenter_month_key] (*)
khsx_dim_customer[customer_key] (1) → khsx_fact_leadtime_workcenter[customer_code] (*)
```

**Lưu ý**: 
- Có thể cần tạo multiple copies của `dim_date` cho role-playing dimensions
- `workcenter_month_key` dùng để aggregate theo tháng

---

## 3. Dashboard Layout

### 3.1 Page Structure

```
┌─────────────────────────────────────────────────────────┐
│  HEADER: "Workcenter Leadtime Analysis"                │
│  Subtitle: "Granular analysis by process step"         │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│  SECTION 1: Filters & Slicers                          │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐│
│  │ Month    │  │ Workcenter│  │ Step     │  │ Customer││
│  │ Slicer   │  │ Slicer    │  │ Slicer   │  │ Slicer  ││
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘│
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│  SECTION 2: Bottleneck Analysis                        │
│  ┌────────────────────────────────────────────────────┐ │
│  │  Visual: Horizontal Bar Chart                     │ │
│  │  Question: "Công đoạn nào có leadtime cao nhất?"  │ │
│  │  Insight: Workcenter với leadtime cao nhất        │ │
│  │  Action: Focus resources vào bottleneck workcenter│ │
│  └────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│  SECTION 3: Leadtime Trends                            │
│  ┌──────────────────────┐  ┌──────────────────────┐    │
│  │  Line Chart          │  │  Heatmap             │    │
│  │  Question: "Leadtime │  │  Question: "Leadtime │    │
│  │  của công đoạn có    │  │  phân bổ như thế nào │    │
│  │  cải thiện không?"   │  │  theo công đoạn và   │    │
│  │  Insight: Trend over │  │  tháng?"             │    │
│  │  time                │  │  Insight: Pattern    │    │
│  │  Action: Identify   │  │  identification      │    │
│  │  deteriorating WC    │  │  Action: Seasonal    │    │
│  └──────────────────────┘  │  adjustments         │    │
│                             └──────────────────────┘    │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│  SECTION 4: Detailed Metrics                           │
│  ┌────────────────────────────────────────────────────┐ │
│  │  Visual: Table với percentiles                     │ │
│  │  Question: "Chi tiết leadtime của từng công đoạn?"│ │
│  │  Insight: Min, Max, P50, P75, P95                 │ │
│  │  Action: Identify outliers và improvement areas   │ │
│  └────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────┘
```

---

## 4. Detailed Visualizations

### 4.1 Bottleneck Analysis

#### Visual: Horizontal Bar Chart - Leadtime by Workcenter

**Visual**: **Horizontal Bar Chart**

**Fields**:
- **Y-axis**: `bom_wc_name` (workcenter name)
- **X-axis**: `avg_leadtime_hours` hoặc `avg_leadtime_days` (tùy chọn đơn vị)
- **Sort**: Descending (highest leadtime first)
- **Color**: Conditional formatting (Red = high, Yellow = medium, Green = low)

**Question**:
> "Công đoạn nào có leadtime cao nhất? Đây có phải là bottleneck không?"

**Insight**:
- Workcenter có leadtime cao nhất = bottleneck
- So sánh leadtime giữa các workcenters
- Identify gap giữa bottleneck và các workcenters khác

**Action**:
- "Focus improvement efforts vào [bottleneck_workcenter]"
- "Review process và identify optimization opportunities"
- "Allocate resources để reduce bottleneck leadtime"

**DAX Measure** (Weighted Average):
```dax
Avg Workcenter Leadtime (Hours) = 
DIVIDE(
    SUM(khsx_fact_leadtime_workcenter[workcenter_weighted_leadtime_hours]),
    SUM(khsx_fact_leadtime_workcenter[qty]),
    0
)
```

```dax
Avg Workcenter Leadtime (Days) = 
DIVIDE(
    SUM(khsx_fact_leadtime_workcenter[workcenter_weighted_leadtime_days]),
    SUM(khsx_fact_leadtime_workcenter[qty]),
    0
)
```

**Formatting**:
- Sort by: Leadtime (descending)
- Show data labels: Yes
- Color coding: Red nếu > P95, Yellow nếu > P75, Green nếu ≤ P75

---

### 4.2 Leadtime Trends

#### Visual 1: Line Chart - Workcenter Leadtime Over Time

**Visual**: **Line Chart**

**Fields**:
- **X-axis**: `workcenter_month_key` (Last 12 months)
- **Y-axis**: `avg_leadtime_hours` hoặc `avg_leadtime_days`
- **Legend**: `bom_wc_name` (different lines for each workcenter)
- **Filters**: Có thể filter theo `step` hoặc `wc_name_group`

**Question**:
> "Leadtime của các công đoạn có cải thiện không? Công đoạn nào đang có xu hướng xấu đi?"

**Insight**:
- Trend của từng workcenter qua thời gian
- Identify workcenters có leadtime tăng
- Compare performance giữa các workcenters

**Action**:
- Nếu workcenter leadtime tăng → "Immediate action needed tại [workcenter]"
- Nếu workcenter leadtime giảm → "Good progress, continue optimization"
- Nếu workcenter leadtime ổn định → "Maintain current performance"

**Formatting**:
- Show markers: Yes
- Different colors cho mỗi workcenter
- Highlight current month: Yes
- Show data labels: Optional

---

#### Visual 2: Heatmap - Leadtime by Workcenter × Month

**Visual**: **Matrix** hoặc **Heatmap**

**Fields**:
- **Rows**: `bom_wc_name` (workcenter)
- **Columns**: `workcenter_month_key` (month)
- **Values**: `avg_leadtime_hours` hoặc `avg_leadtime_days`
- **Color**: Conditional formatting (heatmap colors)

**Question**:
> "Leadtime phân bổ như thế nào theo công đoạn và tháng? Có pattern nào không?"

**Insight**:
- Identify seasonal patterns
- Compare workcenters across months
- Identify months có leadtime cao bất thường

**Action**:
- "Review seasonal factors ảnh hưởng đến [workcenter]"
- "Investigate months có leadtime cao bất thường"
- "Plan resource allocation based on patterns"

**Formatting**:
- Color scale: Green (low) → Yellow (medium) → Red (high)
- Show values: Yes (formatted)
- Conditional formatting: Based on percentile thresholds

---

### 4.3 Detailed Metrics Table

#### Visual: Table - Workcenter Leadtime Statistics

**Visual**: **Table**

**Fields**:
- **Columns**: 
  - `bom_wc_name` (Workcenter)
  - `step` (Process Step)
  - `wc_name_group` (Workcenter Group)
  - `avg_leadtime_hours` (Average - Hours)
  - `avg_leadtime_days` (Average - Days)
  - `min_leadtime_hours` (Min - Hours)
  - `max_leadtime_hours` (Max - Hours)
  - `p50_leadtime_hours` (Median - Hours)
  - `p75_leadtime_hours` (P75 - Hours)
  - `p95_leadtime_hours` (P95 - Hours)
  - `bag_count` (Bag Count)
  - `order_count` (Order Count)
  - `total_qty` (Total Quantity)

**Question**:
> "Chi tiết leadtime của từng công đoạn? Có outliers không?"

**Insight**:
- Complete statistics cho mỗi workcenter
- Identify outliers (high P95 vs P50)
- Compare distribution (P75 - P50 = spread)

**Action**:
- "Focus on workcenters có high P95 (outliers)"
- "Investigate workcenters có high spread (P75 - P50)"
- "Optimize workcenters có high average"

**Formatting**:
- Sort by: `avg_leadtime_hours` (descending)
- Conditional formatting: Highlight high values
- Number format: Hours (1 decimal), Days (2 decimals)

**Note**: Nếu dùng `khsx_fact_leadtime_workcenter_agg`, các percentiles đã được pre-calculated. Nếu dùng base model, cần tính percentiles bằng DAX.

---

### 4.4 Comparison: Workcenters within Same Step

#### Visual: Clustered Column Chart - Leadtime by Workcenter within Step

**Visual**: **Clustered Column Chart**

**Fields**:
- **X-axis**: `step` (Process Step: "1. Plan", "2. TSX", etc.)
- **Y-axis**: `avg_leadtime_hours` hoặc `avg_leadtime_days`
- **Legend**: `bom_wc_name` (different colors for each workcenter)

**Question**:
> "Trong cùng một step (ví dụ: XSX), công đoạn nào có leadtime cao nhất?"

**Insight**:
- So sánh workcenters trong cùng step
- Identify bottleneck workcenter trong mỗi step
- Compare efficiency giữa các workcenters

**Action**:
- "Focus optimization vào workcenter có leadtime cao nhất trong [step]"
- "Learn from best-performing workcenters trong cùng step"
- "Standardize processes across workcenters"

**Formatting**:
- Show data labels: Yes
- Different colors cho mỗi workcenter
- Sort by: Step order

---

## 5. DAX Measures

### 5.1 Weighted Average Leadtime (Hours)

```dax
Avg Workcenter Leadtime (Hours) = 
VAR TotalWeighted = SUM(khsx_fact_leadtime_workcenter[workcenter_weighted_leadtime_hours])
VAR TotalQty = SUM(khsx_fact_leadtime_workcenter[qty])
RETURN
IF(
    TotalQty > 0,
    TotalWeighted / TotalQty,
    BLANK()
)
```

### 5.2 Weighted Average Leadtime (Days)

```dax
Avg Workcenter Leadtime (Days) = 
VAR TotalWeighted = SUM(khsx_fact_leadtime_workcenter[workcenter_weighted_leadtime_days])
VAR TotalQty = SUM(khsx_fact_leadtime_workcenter[qty])
RETURN
IF(
    TotalQty > 0,
    TotalWeighted / TotalQty,
    BLANK()
)
```

### 5.3 Percentiles (nếu dùng base model)

```dax
P50 Workcenter Leadtime (Hours) = 
PERCENTILE.INC(
    khsx_fact_leadtime_workcenter[workcenter_leadtime_hours],
    0.50
)
```

```dax
P75 Workcenter Leadtime (Hours) = 
PERCENTILE.INC(
    khsx_fact_leadtime_workcenter[workcenter_leadtime_hours],
    0.75
)
```

```dax
P95 Workcenter Leadtime (Hours) = 
PERCENTILE.INC(
    khsx_fact_leadtime_workcenter[workcenter_leadtime_hours],
    0.95
)
```

### 5.4 Bottleneck Workcenter

```dax
Bottleneck Workcenter = 
VAR MaxLeadtime = 
    CALCULATE(
        MAX(khsx_fact_leadtime_workcenter[workcenter_leadtime_hours]),
        ALLSELECTED(khsx_fact_leadtime_workcenter[bom_wc_name])
    )
RETURN
CALCULATE(
    MAX(khsx_fact_leadtime_workcenter[bom_wc_name]),
    FILTER(
        ALLSELECTED(khsx_fact_leadtime_workcenter),
        khsx_fact_leadtime_workcenter[workcenter_leadtime_hours] = MaxLeadtime
    )
)
```

---

## 6. Filters & Slicers

### 6.1 Recommended Slicers

1. **Month Slicer**
   - Field: `workcenter_month_key`
   - Type: Slicer (dropdown hoặc list)
   - Default: Last 12 months

2. **Workcenter Slicer**
   - Field: `bom_wc_name`
   - Type: Slicer (multi-select)
   - Default: All selected

3. **Step Slicer**
   - Field: `step`
   - Type: Slicer (multi-select)
   - Default: All selected

4. **Workcenter Group Slicer**
   - Field: `wc_name_group`
   - Type: Slicer (multi-select)
   - Default: All selected

5. **Customer Slicer** (Optional)
   - Field: `customer_code`
   - Type: Slicer (multi-select)
   - Default: All selected

6. **Unit Toggle** (Custom)
   - Toggle giữa Hours và Days
   - Dùng để switch giữa `avg_leadtime_hours` và `avg_leadtime_days`

---

## 7. Integration với Executive Summary

### 7.1 Drill-Through

Từ Executive Summary dashboard, có thể drill-through đến Workcenter Analysis:

**Drill-through Fields**:
- `step` (từ `bottleneck_stage` trong Executive Summary)
- `workcenter_month_key` (từ `month_year_key`)

**Example**:
1. Click vào "XSX" trong Executive Summary bottleneck chart
2. Drill-through → Workcenter Analysis page
3. Filter tự động: `step = "3. XSX"` và `workcenter_month_key = selected month`
4. Hiển thị chi tiết các workcenters trong XSX step

### 7.2 Cross-Filtering

Enable cross-filtering giữa:
- Executive Summary → Workcenter Analysis
- Workcenter Analysis → Order Detail (nếu có)

---

## 8. Best Practices

### 8.1 Performance Optimization

- **Use Aggregated Model**: Dùng `khsx_fact_leadtime_workcenter_agg` cho visuals tổng hợp
- **Use Base Model**: Dùng `khsx_fact_leadtime_workcenter` cho drill-down chi tiết
- **Filter Early**: Apply filters ở slicer level để reduce data volume
- **Limit Time Range**: Default to Last 12 months, không load toàn bộ history

### 8.2 Unit Selection

- **Create Toggle**: Cho phép user switch giữa Hours và Days
- **Default Unit**: Dùng Hours cho workcenter analysis (precision cao hơn)
- **Consistent Formatting**: Format numbers rõ ràng (ví dụ: "12.5 giờ", "0.52 ngày")

### 8.3 Visual Design

- **Color Coding**: Consistent color scheme (Red = high, Yellow = medium, Green = low)
- **Data Labels**: Show values trên charts để dễ đọc
- **Tooltips**: Add tooltips với additional context (order count, bag count, etc.)

---

## 9. Use Cases

### 9.1 Bottleneck Identification

**Scenario**: Xác định công đoạn bottleneck trong XSX

**Steps**:
1. Filter `step = "3. XSX"`
2. View Horizontal Bar Chart (sorted by leadtime descending)
3. Identify workcenter có leadtime cao nhất
4. Drill-down để xem chi tiết orders/bags

**Action**: Focus resources vào bottleneck workcenter

---

### 9.2 Performance Comparison

**Scenario**: So sánh performance giữa các workcenters trong cùng step

**Steps**:
1. Filter `step = "3. XSX"`
2. View Clustered Column Chart
3. Compare leadtime giữa các workcenters
4. Identify best practices từ best-performing workcenters

**Action**: Standardize processes based on best practices

---

### 9.3 Trend Analysis

**Scenario**: Identify workcenters có leadtime tăng

**Steps**:
1. View Line Chart với multiple workcenters
2. Identify workcenters có upward trend
3. Investigate root causes

**Action**: Immediate action needed cho deteriorating workcenters

---

## 10. Troubleshooting

### 10.1 No Data Showing

- **Check Filters**: Ensure slicers không filter out all data
- **Check Date Range**: Verify `workcenter_month_key` có data
- **Check Join**: Verify `bom_wc_name` IS NOT NULL trong source

### 10.2 Incorrect Leadtime Values

- **Check Calculation**: Verify `workcenter_leadtime_days = workcenter_leadtime_hours / 24`
- **Check NULL Handling**: Ensure NULL values được handle correctly
- **Check Weighted Average**: Verify `SUM(weighted) / SUM(qty)` calculation

### 10.3 Performance Issues

- **Use Aggregated Model**: Switch to `khsx_fact_leadtime_workcenter_agg` for better performance
- **Reduce Time Range**: Limit to Last 6-12 months
- **Add Filters**: Apply filters early to reduce data volume

---

## 11. Next Steps

1. **Create Alerts**: Add alerts cho workcenters có leadtime cao bất thường
2. **Create Operational Dashboard**: Real-time monitoring cho production team
3. **Add Forecast**: Predict workcenter leadtime based on historical trends
4. **Integrate with Resource Planning**: Link workcenter leadtime với resource allocation
