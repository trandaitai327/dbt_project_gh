# Data Model Design: Executive Summary - Leadtime Report

## 1. Tổng quan

Document này mô tả thiết kế data model cho Executive Summary của Leadtime Report, bao gồm ERD, lineage graph, và transformation flow.

## 2. Mục tiêu

Executive Summary cung cấp:
- **KPIs chính**: Total Leadtime, On-time Delivery Rate
- **Status**: On Track / At Risk / Off Track
- **Trends**: MoM (Month-over-Month), YoY (Year-over-Year)
- **Bottleneck Analysis**: Giai đoạn nào là bottleneck
- **Alerts**: Cảnh báo khi có vấn đề

## 3. ERD Diagram

```mermaid
erDiagram
    khsx_dim_bag ||--o{ khsx_fact_leadtime_bag : "ref()"
    khsx_fact_leadtime_bag ||--o{ khsx_fact_leadtime_order : "GROUP BY order_id"
    khsx_fact_leadtime_order ||--o{ khsx_fact_leadtime_executive_summary : "GROUP BY month_year"
    dim_date ||--o{ khsx_fact_leadtime_executive_summary : "JOIN planned_date_key"
    
    khsx_dim_bag {
        string bag_key PK
        string order_id
        date planned_date
        date packing_date
        decimal actual_qty_adj
    }
    
    khsx_fact_leadtime_bag {
        string bag_key PK
        string order_id
        int plan_leadtime_days
        int tsx_leadtime_days
        int xsx_leadtime_days
        int wip_leadtime_days
        int packing_leadtime_days
        int total_leadtime_days
        decimal bag_weighted_total_leadtime
    }
    
    khsx_fact_leadtime_order {
        string order_id PK
        int planned_date_key
        int packing_date_key
        decimal po_weighted_avg_total_leadtime
        decimal po_f2l_weighted_total_leadtime
        decimal sum_weighted_total_leadtime
        decimal qty_with_total_leadtime
        decimal po_actual_qty
    }
    
    khsx_fact_leadtime_executive_summary {
        string month_year_key PK
        string month_year
        int planned_date_key
        decimal total_leadtime_current
        decimal total_leadtime_target
        string total_leadtime_status
        decimal total_leadtime_mom
        decimal total_leadtime_yoy
        string total_leadtime_trend
        decimal on_time_delivery_rate_current
        decimal on_time_delivery_rate_target
        string on_time_delivery_rate_status
        string bottleneck_stage
        decimal bottleneck_leadtime
        boolean alert_high_leadtime
        boolean alert_low_on_time_rate
    }
    
    dim_date {
        int date_key PK
        date date
        int year
        int month
    }
```

## 4. Lineage Graph (Data Flow)

```mermaid
graph TD
    A[khsx_dim_bag<br/>Upstream Source] -->|ref| B[khsx_fact_leadtime_bag<br/>Bag-level Leadtime]
    B -->|GROUP BY order_id| C[khsx_fact_leadtime_order<br/>PO-level Leadtime]
    C -->|GROUP BY month_year<br/>+ LAG for MoM/YoY<br/>+ Status calc<br/>+ Bottleneck calc| D[khsx_fact_leadtime_executive_summary<br/>Executive Summary]
    E[dim_date<br/>Time Dimension] -->|JOIN| D
    F[Target Config<br/>Hardcoded/Table] -->|JOIN| D
    D -->|Power BI Import| G[Power BI Dashboard<br/>Executive Summary]
    
    style A fill:#e1f5ff
    style B fill:#fff4e1
    style C fill:#ffe1f5
    style D fill:#e1ffe1
    style G fill:#f5e1ff
```

## 5. Transformation Flow

```mermaid
flowchart TD
    Start[Start: khsx_fact_leadtime_order] --> Step1[Step 1: Monthly Aggregation]
    Step1 -->|GROUP BY month_year<br/>SUM weighted metrics<br/>COUNT orders/bags| Step2[Step 2: Calculate Current Metrics]
    Step2 -->|Weighted Average<br/>Total Leadtime<br/>F2L Leadtime| Step3[Step 3: Join Target Config]
    Step3 -->|Compare with targets<br/>Calculate Status| Step4[Step 4: Calculate Trends]
    Step4 -->|LAG window functions<br/>MoM, YoY<br/>Trend direction| Step5[Step 5: Identify Bottleneck]
    Step5 -->|Compare stage leadtimes<br/>Find max| Step6[Step 6: Generate Alerts]
    Step6 -->|Threshold checks<br/>Flag issues| End[Output: Executive Summary]
    
    style Start fill:#e1f5ff
    style End fill:#e1ffe1
```

## 6. Chi tiết Transformation Steps

### Step 1: Monthly Aggregation
```sql
SELECT
    TO_CHAR(TO_DATE(planned_date_key::text, 'YYYYMMDD'), 'YYYY-MM') AS month_year,
    planned_date_key,
    packing_date_key,
    SUM(po_f2l_weighted_total_leadtime) AS sum_f2l_weighted,
    SUM(po_actual_qty) AS total_qty,
    SUM(sum_weighted_total_leadtime) AS sum_weighted,
    SUM(qty_with_total_leadtime) AS qty_with_leadtime,
    COUNT(DISTINCT order_id) AS po_count,
    SUM(po_bag_count) AS bag_count
FROM khsx_fact_leadtime_order
GROUP BY month_year, planned_date_key, packing_date_key
```

### Step 2: Calculate Current Metrics
- Weighted Average Total Leadtime = `sum_weighted / qty_with_leadtime`
- Weighted Average F2L Leadtime = `sum_f2l_weighted / total_qty`
- On-time Delivery Rate (cần thêm logic từ order completion dates)

### Step 3: Calculate Status
- On Track: ≤ 95% of target
- At Risk: 80-95% of target
- Off Track: < 80% of target

### Step 4: Calculate Trends
- MoM: `current - LAG(current, 1)`
- YoY: `current - LAG(current, 12)`
- Trend: Improving / Stable / Declining

### Step 5: Identify Bottleneck
- Compare weighted average leadtime của các stages (Plan, TSX, XSX, Packing)
- Stage có leadtime cao nhất = bottleneck

### Step 6: Generate Alerts
- `alert_high_leadtime`: leadtime > 20 ngày
- `alert_low_on_time_rate`: on-time rate < 80%

## 7. Model Schema

### khsx_fact_leadtime_executive_summary

**Granularity**: 1 row per month-year

**Key Fields**:
- `month_year_key` (PK): YYYYMM (integer)
- `month_year`: YYYY-MM (string)
- `planned_date_key`: Date key for planned month
- `packing_date_key`: Date key for packing month

**Metrics**:
- `total_leadtime_current`: Weighted average total leadtime
- `total_leadtime_target`: Target (15 days)
- `total_leadtime_status`: On Track / At Risk / Off Track
- `total_leadtime_mom`: Change vs last month
- `total_leadtime_yoy`: Change vs same period last year
- `total_leadtime_trend`: Improving / Stable / Declining

- `on_time_delivery_rate_current`: % on-time deliveries
- `on_time_delivery_rate_target`: Target (85%)
- `on_time_delivery_rate_status`: On Track / At Risk / Off Track
- `on_time_delivery_rate_mom`: Change vs last month
- `on_time_delivery_rate_yoy`: Change vs same period last year
- `on_time_delivery_rate_trend`: Improving / Stable / Declining

**Bottleneck Analysis**:
- `bottleneck_stage`: Plan / TSX / XSX / Packing
- `bottleneck_leadtime`: Leadtime of bottleneck stage
- `bottleneck_change_mom`: Change vs last month

**Counts**:
- `po_count`: Number of POs in month
- `bag_count`: Number of bags in month
- `total_qty`: Total quantity

**Alerts**:
- `alert_high_leadtime`: TRUE if leadtime > 20 days
- `alert_low_on_time_rate`: TRUE if on-time rate < 80%
- `alert_bottleneck_change`: TRUE if bottleneck changed significantly

## 8. Dependencies

**Upstream Models**:
- `khsx_fact_leadtime_order` (primary source)
- `dim_date` (for time dimensions - optional)

**Downstream Usage**:
- Power BI Executive Summary Dashboard
- Reporting tools

## 9. Performance Considerations

- Materialized as `table` for fast query performance
- Indexes on:
  - `month_year_key` (primary key)
  - `planned_date_key`
  - `packing_date_key`
- Monthly aggregation reduces data volume significantly

## 10. Future Enhancements

- Add customer-level aggregation
- Add LOP-level aggregation
- Add working days calculation (exclude weekends/holidays)
- Add forecast/prediction metrics
