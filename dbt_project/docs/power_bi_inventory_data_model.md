# Power BI Data Model - Hệ thống Quản lý Tồn kho

## 📋 Tổng quan

Tài liệu này mô tả cấu trúc data model cho báo cáo tồn kho trong Power BI, bao gồm các bảng fact và aggregation tables được xây dựng từ dbt.

### Data Model Overview

```mermaid
graph TB
    subgraph "Data Sources"
        S1[Raw Database<br/>tblDailyStock]
    end
    
    subgraph "dbt Staging Layer"
        ST1[stg_daily_stock<br/>View]
    end
    
    subgraph "dbt Marts Layer"
        F1[fact_daily_stock<br/>Fact Table<br/>613K rows]
        D1[dim_date<br/>Date Dimension]
        D2[dim_item<br/>Item Dimension]
    end
    
    subgraph "dbt Aggregation Layer"
        A1[agg_inventory_period<br/>Period Aggregation<br/>1.1M rows]
        A2[agg_inventory_item_analysis<br/>Item Analysis<br/>8K rows]
    end
    
    subgraph "Power BI"
        P1[Dashboards<br/>& Reports]
    end
    
    S1 -->|Extract| ST1
    ST1 -->|Transform| F1
    F1 -->|Aggregate| A1
    F1 -->|Aggregate| A2
    
    F1 -->|Load| P1
    A1 -->|Load| P1
    A2 -->|Load| P1
    D1 -->|Load| P1
    D2 -->|Load| P1
    
    style S1 fill:#ffcccc
    style ST1 fill:#ffffcc
    style F1 fill:#ccffcc
    style D1 fill:#ccccff
    style D2 fill:#ccccff
    style A1 fill:#ffccff
    style A2 fill:#ffccff
    style P1 fill:#ccffff
```

## 🗂️ Cấu trúc Data Model

### 1. Fact Tables (Bảng Sự kiện)

#### `fact_daily_stock`
**Mục đích**: Bảng fact chi tiết theo ngày, chứa tất cả thông tin tồn kho hàng ngày.

**Cấu trúc**:
- **Grain**: 1 dòng = 1 ngày + 1 item + 1 kho + 1 vị trí
- **Số dòng**: ~613,962 dòng (tùy theo dữ liệu)

**Các cột chính**:
- **Dimensions**: `trans_date`, `warehouse_code`, `location_code`, `item_no`
- **Tồn đầu kỳ**: `begin_qty`, `begin_weight`, `begin_24k_weight`
- **Nhập**: `stock_in_qty`, `stock_in_weight`, `stock_in_24k_weight`
- **Xuất**: `stock_out_qty`, `stock_out_weight`, `stock_out_24k_weight`
- **Tồn cuối kỳ**: `ending_qty`, `ending_weight`, `ending_24k_weight`
- **Biến động**: `net_qty_change`, `net_weight_change`, `net_24k_weight_change`
- **Tỷ lệ phân tích**:
  - `qty_change_percent` - % thay đổi số lượng so với tồn đầu kỳ
  - `weight_change_percent` - % thay đổi khối lượng so với tồn đầu kỳ
  - `weight_24k_change_percent` - % thay đổi khối lượng 24K so với tồn đầu kỳ
  - `out_in_qty_ratio_percent` - % xuất so với nhập (số lượng)
  - `out_in_weight_ratio_percent` - % xuất so với nhập (khối lượng)
  - `out_in_24k_weight_ratio_percent` - % xuất so với nhập (khối lượng 24K)

**Use Cases**:
- Phân tích chi tiết theo ngày
- Theo dõi biến động hàng ngày
- Tạo biểu đồ time series
- Drill-down từ báo cáo tổng hợp

---

### 2. Aggregation Tables (Bảng Tổng hợp)

#### `agg_inventory_period`
**Mục đích**: Tổng hợp tồn kho theo kỳ (tuần/tháng/quý/năm) để báo cáo và so sánh.

**Cấu trúc**:
- **Grain**: 1 dòng = 1 kỳ + 1 item + 1 kho + 1 vị trí
- **Số dòng**: ~1,111,351 dòng (nhiều hơn fact vì có nhiều kỳ: tuần, tháng, quý, năm)

**Các cột chính**:
- **Dimensions thời gian**: 
  - `year_number`, `quarter_number`, `month_number`, `month_name_vi`
  - `week_of_year`, `week_range`
- **Dimensions khác**: `warehouse_code`, `location_code`, `item_no`
- **Tồn đầu kỳ**: `period_begin_qty`, `period_begin_weight`, `period_begin_24k_weight`
- **Tổng nhập trong kỳ**: `period_stock_in_qty`, `period_stock_in_weight`, `period_stock_in_24k_weight`
- **Tổng xuất trong kỳ**: `period_stock_out_qty`, `period_stock_out_weight`, `period_stock_out_24k_weight`
- **Tồn cuối kỳ**: `period_ending_qty`, `period_ending_weight`, `period_ending_24k_weight`
- **Kiểm tra**: `calculated_ending_qty`, `calculated_ending_weight`, `calculated_ending_24k_weight`

**Use Cases**:
- Báo cáo theo tuần/tháng/quý/năm
- So sánh giữa các kỳ
- Dashboard tổng hợp
- Phân tích xu hướng theo kỳ

---

#### `agg_inventory_item_analysis`
**Mục đích**: Phân tích item để xác định item sử dụng nhiều, tồn nhiều, và tồn lâu.

**Cấu trúc**:
- **Grain**: 1 dòng = 1 item + 1 kho + 1 vị trí (tổng hợp toàn bộ thời gian)
- **Số dòng**: ~8,052 dòng

**Các cột chính**:
- **Dimensions**: `item_no`, `warehouse_code`, `location_code`
- **Thống kê sử dụng** (Item sử dụng nhiều):
  - `total_stock_in_qty`, `total_stock_in_weight`, `total_stock_in_24k_weight`
  - `total_stock_out_qty`, `total_stock_out_weight`, `total_stock_out_24k_weight`
  - `total_usage_qty`, `total_usage_weight`, `total_usage_24k_weight`
  - `days_with_movement` - Số ngày có biến động
- **Thống kê tồn kho** (Item tồn nhiều):
  - `avg_ending_qty`, `max_ending_qty`
  - `avg_ending_weight`, `max_ending_weight`
  - `avg_ending_24k_weight`, `max_ending_24k_weight`
  - `days_with_inventory` - Số ngày có tồn kho
- **Thống kê tuổi vàng** (Item tồn lâu):
  - `max_inventory_age_days` - Tuổi vàng tối đa (ngày)
  - `avg_inventory_age_days` - Tuổi vàng trung bình
  - `total_inventory_age_days` - Tổng số ngày tồn kho
- **Ranking**:
  - `rank_by_usage_qty` - Xếp hạng theo sử dụng
  - `rank_by_max_inventory_qty` - Xếp hạng theo tồn tối đa
  - `rank_by_max_age` - Xếp hạng theo tuổi vàng

**Use Cases**:
- Tìm item sử dụng nhiều nhất
- Tìm item tồn kho nhiều nhất
- Phân tích tuổi vàng (item tồn lâu)
- ABC Analysis
- Inventory optimization

---

### 3. Dimension Tables (Bảng Chiều)

#### `dim_date`
**Mục đích**: Bảng dimension ngày tháng để filter và group theo thời gian.

**Các cột chính**:
- `date_day` - Ngày (Primary Key)
- `day_of_month`, `week_of_year`, `week_of_month`
- `month_number`, `month_name_vi`
- `quarter_number`, `year_number`
- `week_range` - Khoảng thời gian tuần (DD/MM - DD/MM)

**Use Cases**:
- Filter theo ngày/tháng/quý/năm
- Group by thời gian
- Tạo calendar trong Power BI

---

#### `dim_item` (Optional)
**Mục đích**: Thông tin chi tiết về item.

**Các cột chính**:
- `item_no` - Primary Key
- `drawing_no`, `lop`, `std_weight`
- `tech_group`, `designer_2d`, `designer_3d`

**Use Cases**:
- Join với fact tables để lấy thông tin item
- Filter theo nhóm kỹ thuật, designer
- Phân tích theo đặc tính item

---

## 🔗 Mối quan hệ (Relationships)

### Star Schema Diagram

```mermaid
erDiagram
    dim_date ||--o{ fact_daily_stock : "date_day = trans_date"
    dim_item ||--o{ fact_daily_stock : "item_no"
    dim_item ||--o{ agg_inventory_period : "item_no"
    dim_item ||--o{ agg_inventory_item_analysis : "item_no"
    
    dim_date {
        date date_day PK
        int year_number
        int quarter_number
        int month_number
        string month_name_vi
        int week_of_year
        string week_range
    }
    
    dim_item {
        string item_no PK
        string drawing_no
        string lop
        decimal std_weight
        string tech_group
        string designer_2d
        string designer_3d
    }
    
    fact_daily_stock {
        date trans_date
        string warehouse_code
        string location_code
        string item_no FK
        decimal begin_qty
        decimal begin_weight
        decimal begin_24k_weight
        decimal stock_in_qty
        decimal stock_in_weight
        decimal stock_in_24k_weight
        decimal stock_out_qty
        decimal stock_out_weight
        decimal stock_out_24k_weight
        decimal ending_qty
        decimal ending_weight
        decimal ending_24k_weight
        decimal net_qty_change
        decimal net_weight_change
        decimal net_24k_weight_change
        decimal qty_change_percent
        decimal weight_change_percent
        decimal weight_24k_change_percent
        decimal out_in_qty_ratio_percent
        decimal out_in_weight_ratio_percent
        decimal out_in_24k_weight_ratio_percent
    }
    
    agg_inventory_period {
        int year_number
        int quarter_number
        int month_number
        string month_name_vi
        int week_of_year
        string week_range
        string warehouse_code
        string location_code
        string item_no FK
        decimal period_begin_qty
        decimal period_begin_weight
        decimal period_begin_24k_weight
        decimal period_stock_in_qty
        decimal period_stock_in_weight
        decimal period_stock_in_24k_weight
        decimal period_stock_out_qty
        decimal period_stock_out_weight
        decimal period_stock_out_24k_weight
        decimal period_ending_qty
        decimal period_ending_weight
        decimal period_ending_24k_weight
    }
    
    agg_inventory_item_analysis {
        string item_no FK
        string warehouse_code
        string location_code
        decimal total_stock_in_qty
        decimal total_stock_in_weight
        decimal total_stock_in_24k_weight
        decimal total_stock_out_qty
        decimal total_stock_out_weight
        decimal total_stock_out_24k_weight
        decimal total_usage_qty
        decimal total_usage_weight
        decimal total_usage_24k_weight
        int days_with_movement
        decimal avg_ending_qty
        decimal max_ending_qty
        decimal avg_ending_weight
        decimal max_ending_weight
        decimal avg_ending_24k_weight
        decimal max_ending_24k_weight
        int days_with_inventory
        int max_inventory_age_days
        int avg_inventory_age_days
        int total_inventory_age_days
        int rank_by_usage_qty
        int rank_by_max_inventory_qty
        int rank_by_max_age
    }
```

### Data Flow Diagram (dbt Pipeline)

```mermaid
flowchart TD
    A[Raw Data<br/>tblDailyStock] -->|stg_daily_stock| B[Staging Layer<br/>stg_daily_stock]
    B -->|fact_daily_stock| C[Fact Table<br/>fact_daily_stock]
    
    C -->|Aggregation| D[Aggregation Tables]
    D --> E[agg_inventory_period<br/>Tổng hợp theo kỳ]
    D --> F[agg_inventory_item_analysis<br/>Phân tích item]
    
    G[dim_date<br/>Date Dimension] -.->|Join| C
    G -.->|Join| E
    
    H[dim_item<br/>Item Dimension] -.->|Join| C
    H -.->|Join| E
    H -.->|Join| F
    
    C -->|Power BI| I[Power BI Reports]
    E -->|Power BI| I
    F -->|Power BI| I
    G -->|Power BI| I
    H -->|Power BI| I
    
    style A fill:#ffcccc
    style B fill:#ffffcc
    style C fill:#ccffcc
    style D fill:#ccccff
    style E fill:#ccccff
    style F fill:#ccccff
    style G fill:#ffccff
    style H fill:#ffccff
    style I fill:#ffcccc
```

### Star Schema Visualization

```mermaid
graph TB
    subgraph "Dimension Tables"
        D1[dim_date<br/>📅 Date Dimension<br/>date_day PK]
        D2[dim_item<br/>📦 Item Dimension<br/>item_no PK]
    end
    
    subgraph "Fact Table"
        F1[fact_daily_stock<br/>📊 Daily Inventory Facts<br/>~613K rows<br/>Grain: Date + Item + Warehouse + Location]
    end
    
    subgraph "Aggregation Tables"
        A1[agg_inventory_period<br/>📈 Period Aggregation<br/>~1.1M rows<br/>Grain: Period + Item + Warehouse + Location]
        A2[agg_inventory_item_analysis<br/>📉 Item Analysis<br/>~8K rows<br/>Grain: Item + Warehouse + Location]
    end
    
    D1 -->|1:N<br/>date_day = trans_date| F1
    D2 -->|1:N<br/>item_no| F1
    D2 -->|1:N<br/>item_no| A1
    D2 -->|1:N<br/>item_no| A2
    
    F1 -.->|Source Data| A1
    F1 -.->|Source Data| A2
    
    style D1 fill:#e1f5ff
    style D2 fill:#e1f5ff
    style F1 fill:#fff4e1
    style A1 fill:#e8f5e9
    style A2 fill:#e8f5e9
```

### Table Relationships Detail

```mermaid
graph LR
    subgraph "Primary Relationships"
        D1[dim_date] -->|One-to-Many| F1[fact_daily_stock]
        D2[dim_item] -->|One-to-Many| F1
        D2 -->|One-to-Many| A1[agg_inventory_period]
        D2 -->|One-to-Many| A2[agg_inventory_item_analysis]
    end
    
    subgraph "Data Dependencies"
        F1 -.->|Aggregates to| A1
        F1 -.->|Aggregates to| A2
    end
    
    style D1 fill:#b3d9ff
    style D2 fill:#b3d9ff
    style F1 fill:#ffd9b3
    style A1 fill:#b3ffb3
    style A2 fill:#b3ffb3
```

### Chi tiết Relationships:

1. **dim_date[date_day] → fact_daily_stock[trans_date]**
   - Type: One-to-Many
   - Cross filter direction: Single (dim_date filters fact_daily_stock)

2. **dim_date[date_day] → agg_inventory_period** (nếu có cột date)
   - Note: `agg_inventory_period` không có `trans_date`, chỉ có `year_number`, `month_number`, etc.
   - Có thể tạo calculated column hoặc relationship gián tiếp

3. **dim_item[item_no] → fact_daily_stock[item_no]**
   - Type: One-to-Many
   - Cross filter direction: Single

4. **dim_item[item_no] → agg_inventory_period[item_no]**
   - Type: One-to-Many
   - Cross filter direction: Single

5. **dim_item[item_no] → agg_inventory_item_analysis[item_no]**
   - Type: One-to-Many
   - Cross filter direction: Single

---

## 📊 Gợi ý sử dụng trong Power BI

### 1. Import Data

**Bước 1**: Import các bảng vào Power BI
- `fact_daily_stock`
- `agg_inventory_period`
- `agg_inventory_item_analysis`
- `dim_date`
- `dim_item` (nếu có)

**Bước 2**: Đặt tên bảng rõ ràng
- Đổi tên thành: `Fact Daily Stock`, `Agg Inventory Period`, `Dim Date`, etc.

### 2. Tạo Relationships

1. **dim_date → fact_daily_stock**
   - `dim_date[date_day]` → `fact_daily_stock[trans_date]`

2. **dim_item → fact_daily_stock**
   - `dim_item[item_no]` → `fact_daily_stock[item_no]`

3. **dim_item → agg_inventory_period**
   - `dim_item[item_no]` → `agg_inventory_period[item_no]`

4. **dim_item → agg_inventory_item_analysis**
   - `dim_item[item_no]` → `agg_inventory_item_analysis[item_no]`

**Lưu ý**: `agg_inventory_period` và `agg_inventory_item_analysis` không có relationship trực tiếp với `dim_date` vì không có cột `date_day`. Có thể:
- Tạo calculated table hoặc column để join
- Hoặc sử dụng filter riêng biệt

### 3. Tạo Measures (Đo lường)

#### Measures cho `fact_daily_stock`:

```DAX
-- Tồn kho hiện tại (ngày mới nhất)
Current Inventory Qty = 
CALCULATE(
    SUM('Fact Daily Stock'[ending_qty]),
    LASTDATE('Fact Daily Stock'[trans_date])
)

-- Tổng nhập trong kỳ
Total Stock In = SUM('Fact Daily Stock'[stock_in_qty])

-- Tổng xuất trong kỳ
Total Stock Out = SUM('Fact Daily Stock'[stock_out_qty])

-- Tỷ lệ xuất/nhập
Out In Ratio = 
DIVIDE(
    [Total Stock Out],
    [Total Stock In],
    0
) * 100
```

#### Measures cho `agg_inventory_period`:

```DAX
-- Tồn đầu kỳ
Period Begin Qty = SUM('Agg Inventory Period'[period_begin_qty])

-- Tồn cuối kỳ
Period Ending Qty = SUM('Agg Inventory Period'[period_ending_qty])

-- Tổng nhập kỳ
Period Stock In = SUM('Agg Inventory Period'[period_stock_in_qty])

-- Tổng xuất kỳ
Period Stock Out = SUM('Agg Inventory Period'[period_stock_out_qty])
```

#### Measures cho `agg_inventory_item_analysis`:

```DAX
-- Top 10 Item sử dụng nhiều
Top 10 Usage Items = 
TOPN(
    10,
    'Agg Inventory Item Analysis',
    [Total Usage Qty],
    DESC
)

-- Item tồn lâu nhất
Max Age Days = MAX('Agg Inventory Item Analysis'[max_inventory_age_days])
```

### 4. Tạo Visualizations

#### Dashboard 1: Tổng quan Tồn kho Hàng ngày
- **Data**: `fact_daily_stock` + `dim_date`
- **Visuals**:
  - Line chart: Tồn kho theo ngày (ending_qty)
  - Column chart: Nhập/Xuất hàng ngày
  - Card: Tồn kho hiện tại
  - Table: Chi tiết theo item

#### Dashboard 2: Báo cáo Theo kỳ
- **Data**: `agg_inventory_period` + `dim_item`
- **Visuals**:
  - Matrix: Tồn đầu kỳ - Nhập - Xuất - Tồn cuối kỳ (theo tháng)
  - Waterfall chart: Biến động tồn kho theo kỳ
  - Comparison chart: So sánh giữa các tháng

#### Dashboard 3: Phân tích Item
- **Data**: `agg_inventory_item_analysis` + `dim_item`
- **Visuals**:
  - Top N chart: Item sử dụng nhiều nhất
  - Top N chart: Item tồn nhiều nhất
  - Scatter chart: Sử dụng vs Tồn kho
  - Table: Item tồn lâu (tuổi vàng)

### 5. Slicers (Bộ lọc)

Tạo slicers cho:
- **Thời gian**: `dim_date[date_day]`, `dim_date[month_name_vi]`, `dim_date[year_number]`
- **Item**: `dim_item[item_no]`, `dim_item[tech_group]`
- **Kho**: `fact_daily_stock[warehouse_code]`
- **Vị trí**: `fact_daily_stock[location_code]`

### 6. Best Practices

1. **Performance**:
   - Sử dụng `agg_inventory_period` cho báo cáo tổng hợp (nhanh hơn)
   - Sử dụng `fact_daily_stock` chỉ khi cần chi tiết theo ngày
   - Đặt `agg_inventory_item_analysis` ở chế độ Import (không DirectQuery)

2. **Data Refresh**:
   - Refresh `fact_daily_stock` hàng ngày
   - Refresh `agg_inventory_period` và `agg_inventory_item_analysis` sau khi fact được update

3. **Naming Convention**:
   - Measures: `[Measure Name]` (không có space)
   - Columns: `Column Name` (có space)
   - Tables: `Table Name` (có space)

4. **Calculated Columns vs Measures**:
   - Sử dụng **Measures** cho tính toán động (tổng, trung bình, tỷ lệ)
   - Sử dụng **Calculated Columns** cho logic cố định (category, flag)

---

## 📝 Use Cases cụ thể

### Use Cases Overview

```mermaid
graph TB
    subgraph "Use Case 1: Daily Inventory Tracking"
        UC1[fact_daily_stock<br/>+ dim_date<br/>+ dim_item]
        UC1 --> V1[Line Charts<br/>Time Series<br/>Daily Metrics]
    end
    
    subgraph "Use Case 2: Period Reporting"
        UC2[agg_inventory_period<br/>+ dim_item]
        UC2 --> V2[Matrix Tables<br/>Waterfall Charts<br/>Period Comparison]
    end
    
    subgraph "Use Case 3: Item Analysis"
        UC3[agg_inventory_item_analysis<br/>+ dim_item]
        UC3 --> V3[Top N Charts<br/>Scatter Plots<br/>Ranking Tables]
    end
    
    subgraph "Use Case 4: Detailed Research"
        UC4[fact_daily_stock<br/>All Columns]
        UC4 --> V4[Detailed Tables<br/>Export to Excel<br/>Drill-down Analysis]
    end
    
    style UC1 fill:#e1f5ff
    style UC2 fill:#fff4e1
    style UC3 fill:#e8f5e9
    style UC4 fill:#fce4ec
    style V1 fill:#b3d9ff
    style V2 fill:#ffd9b3
    style V3 fill:#b3ffb3
    style V4 fill:#ffb3d9
```

### Use Case 1: Theo dõi tồn kho theo số lượng (pcs), quy đổi khối lượng 24K và khối lượng thực tế

**Data**: `fact_daily_stock`
**Visuals**:
- 3 Line charts song song:
  - `ending_qty` (số lượng pcs)
  - `ending_24k_weight` (khối lượng 24K)
  - `ending_weight` (khối lượng thực tế)
- Slicer: `warehouse_code`, `item_no`, `trans_date`

### Use Case 2: Theo dõi tồn đầu kỳ – nhập – xuất – tồn cuối kỳ theo khoảng thời gian

**Data**: `agg_inventory_period`
**Visuals**:
- Matrix table:
  - Rows: `month_name_vi`, `item_no`
  - Values: `period_begin_qty`, `period_stock_in_qty`, `period_stock_out_qty`, `period_ending_qty`
- Slicer: `year_number`, `quarter_number`, `warehouse_code`

### Use Case 3: Theo dõi biến động đầu vào – đầu ra và lượng vàng theo ngày

**Data**: `fact_daily_stock`
**Visuals**:
- Waterfall chart: `net_qty_change`, `net_weight_change`, `net_24k_weight_change`
- Line chart: `stock_in_qty` vs `stock_out_qty` theo ngày
- Slicer: `trans_date`, `item_no`

### Use Case 4: Phân tích tồn kho theo tuổi vàng

**Data**: `agg_inventory_item_analysis`
**Visuals**:
- Bar chart: `max_inventory_age_days` (Top 20)
- Scatter chart: `max_inventory_age_days` vs `max_ending_qty`
- Table: Filter `max_inventory_age_days > 90` (tồn > 3 tháng)

### Use Case 5: Theo dõi item sử dụng nhiều, item tồn nhiều và item tồn lâu

**Data**: `agg_inventory_item_analysis`
**Visuals**:
- 3 Top N charts:
  - Top 10 `total_usage_qty` (sử dụng nhiều)
  - Top 10 `max_ending_qty` (tồn nhiều)
  - Top 10 `max_inventory_age_days` (tồn lâu)
- Table: Sort by `rank_by_usage_qty`, `rank_by_max_inventory_qty`, `rank_by_max_age`

### Use Case 6: Bảng chi tiết tồn kho theo từng mục để nghiên cứu

**Data**: `fact_daily_stock`
**Visuals**:
- Detailed table với tất cả columns
- Filters: `trans_date`, `warehouse_code`, `location_code`, `item_no`
- Export to Excel functionality

---

## 🔧 Troubleshooting

### Vấn đề 1: Relationship không hoạt động
- **Nguyên nhân**: Data type không khớp (text vs number)
- **Giải pháp**: Đảm bảo `item_no` và `date_day` có cùng data type

### Vấn đề 2: Performance chậm
- **Nguyên nhân**: Sử dụng `fact_daily_stock` cho báo cáo tổng hợp
- **Giải pháp**: Chuyển sang `agg_inventory_period`

### Vấn đề 3: Measures trả về blank
- **Nguyên nhân**: Filter context không đúng
- **Giải pháp**: Kiểm tra relationships và sử dụng `CALCULATE()` với `ALL()` nếu cần

---

## 📚 Tài liệu tham khảo

- [Power BI Data Modeling Best Practices](https://docs.microsoft.com/power-bi/guidance/star-schema)
- [DAX Guide](https://dax.guide/)
- [Power BI Performance Guide](https://docs.microsoft.com/power-bi/guidance/power-bi-optimization)

---

**Version**: 1.0  
**Last Updated**: 2024  
**Author**: Data Team

