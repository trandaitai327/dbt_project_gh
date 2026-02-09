# Hướng dẫn Xây dựng Báo cáo Power BI - Quản lý Tồn kho Vàng

## 📋 Mục lục

1. [Tổng quan về Data Models](#tổng-quan-về-data-models)
2. [Giải thích chi tiết các Models](#giải-thích-chi-tiết-các-models)
3. [Cấu trúc Báo cáo Power BI](#cấu-trúc-báo-cáo-power-bi)
4. [Hướng dẫn Xây dựng từng Trang](#hướng-dẫn-xây-dựng-từng-trang)
5. [DAX Measures cần thiết](#dax-measures-cần-thiết)
6. [Best Practices](#best-practices)

---

## 📊 Tổng quan về Data Models

### Kiến trúc dữ liệu

```
stg_daily_stock (staging)
    ↓
fact_daily_stock (fact table - chi tiết theo ngày)
    ↓
    ├──→ agg_inventory_period (aggregated theo kỳ)
    └──→ agg_inventory_item_analysis (phân tích theo item)
```

### 3 Models chính

| Model | Mục đích | Granularity | Use Case |
|-------|----------|-------------|----------|
| **fact_daily_stock** | Dữ liệu tồn kho chi tiết theo ngày | Ngày × Kho × Vị trí × Item | Tra cứu chi tiết, biến động theo ngày |
| **agg_inventory_period** | Tổng hợp theo kỳ thời gian | Kỳ × Kho × Vị trí × Item | Báo cáo tồn đầu/nhập/xuất/tồn cuối kỳ |
| **agg_inventory_item_analysis** | Phân tích theo item | Item × Kho × Vị trí | Phân tích item sử dụng nhiều, tồn nhiều, tồn lâu |

---

## 🔍 Giải thích chi tiết các Models

### 1. fact_daily_stock

#### Mục đích
Bảng fact chi tiết theo ngày, lưu trữ tất cả thông tin tồn kho hàng ngày cho từng item tại từng kho/vị trí.

#### Cấu trúc dữ liệu

**Dimensions (Keys)**:
- `trans_date`: Ngày giao dịch
- `warehouse_code`: Mã kho
- `location_code`: Mã vị trí
- `item_no`: Mã item

**Measures - Số lượng (PCS)**:
- `begin_qty`: Tồn đầu ngày (pcs)
- `stock_in_qty`: Nhập trong ngày (pcs)
- `stock_out_qty`: Xuất trong ngày (pcs)
- `ending_qty`: Tồn cuối ngày (pcs)

**Measures - Trọng lượng thực tế**:
- `begin_weight`: Tồn đầu ngày (trọng lượng thực)
- `stock_in_weight`: Nhập trong ngày (trọng lượng thực)
- `stock_out_weight`: Xuất trong ngày (trọng lượng thực)
- `ending_weight`: Tồn cuối ngày (trọng lượng thực)

**Measures - Trọng lượng quy đổi 24K**:
- `begin_24k_weight`: Tồn đầu ngày (24K)
- `stock_in_24k_weight`: Nhập trong ngày (24K)
- `stock_out_24k_weight`: Xuất trong ngày (24K)
- `ending_24k_weight`: Tồn cuối ngày (24K)

**Calculated Metrics**:
- `net_qty_change`: Biến động ròng số lượng = Nhập - Xuất
- `net_weight_change`: Biến động ròng trọng lượng
- `net_24k_weight_change`: Biến động ròng 24K
- `qty_change_percent`: % thay đổi số lượng so với tồn đầu
- `weight_change_percent`: % thay đổi trọng lượng
- `weight_24k_change_percent`: % thay đổi 24K
- `out_in_qty_ratio_percent`: Tỷ lệ xuất/nhập (%)
- `out_in_weight_ratio_percent`: Tỷ lệ xuất/nhập trọng lượng (%)
- `out_in_24k_weight_ratio_percent`: Tỷ lệ xuất/nhập 24K (%)

#### Logic nghiệp vụ
- **Công thức kiểm tra**: `ending_qty = begin_qty + stock_in_qty - stock_out_qty`
- Dữ liệu được tính toán từ staging table `stg_daily_stock`
- Tất cả metrics được tính cho cả 3 đơn vị: PCS, Trọng lượng thực, 24K

#### Use Cases trong Power BI
- ✅ Tra cứu chi tiết tồn kho theo ngày
- ✅ Theo dõi biến động nhập/xuất theo ngày
- ✅ Phân tích xu hướng theo thời gian
- ✅ Drill-down từ báo cáo tổng hợp xuống chi tiết

---

### 2. agg_inventory_period

#### Mục đích
Tổng hợp tồn kho theo kỳ thời gian (tuần, tháng, quý, năm) với 4 chỉ số chính: Tồn đầu kỳ, Nhập, Xuất, Tồn cuối kỳ.

#### Cấu trúc dữ liệu

**Dimensions**:
- `year_number`: Năm
- `quarter_number`: Quý
- `month_number`: Tháng
- `month_name_vi`: Tên tháng (tiếng Việt)
- `week_of_year`: Tuần trong năm
- `week_range`: Khoảng tuần (dd/mm - dd/mm)
- `warehouse_code`: Mã kho
- `location_code`: Mã vị trí
- `item_no`: Mã item

**Measures - Tồn đầu kỳ**:
- `period_begin_qty`: Tồn đầu kỳ (pcs)
- `period_begin_weight`: Tồn đầu kỳ (trọng lượng)
- `period_begin_24k_weight`: Tồn đầu kỳ (24K)

**Measures - Nhập trong kỳ**:
- `period_stock_in_qty`: Tổng nhập (pcs)
- `period_stock_in_weight`: Tổng nhập (trọng lượng)
- `period_stock_in_24k_weight`: Tổng nhập (24K)

**Measures - Xuất trong kỳ**:
- `period_stock_out_qty`: Tổng xuất (pcs)
- `period_stock_out_weight`: Tổng xuất (trọng lượng)
- `period_stock_out_24k_weight`: Tổng xuất (24K)

**Measures - Tồn cuối kỳ**:
- `period_ending_qty`: Tồn cuối kỳ (pcs)
- `period_ending_weight`: Tồn cuối kỳ (trọng lượng)
- `period_ending_24k_weight`: Tồn cuối kỳ (24K)

**Calculated - Kiểm tra**:
- `calculated_ending_qty`: Tồn cuối tính toán = Tồn đầu + Nhập - Xuất
- `calculated_ending_weight`: Tồn cuối tính toán (trọng lượng)
- `calculated_ending_24k_weight`: Tồn cuối tính toán (24K)

#### Logic nghiệp vụ

1. **Tồn đầu kỳ**: Lấy giá trị `begin_qty` của ngày đầu tiên trong kỳ
2. **Nhập/Xuất trong kỳ**: Tổng hợp tất cả nhập/xuất trong kỳ
3. **Tồn cuối kỳ**: Lấy giá trị `ending_qty` của ngày cuối cùng trong kỳ
4. **Validation**: `calculated_ending_qty` phải bằng `period_ending_qty`

#### Use Cases trong Power BI
- ✅ Báo cáo tồn đầu/nhập/xuất/tồn cuối kỳ
- ✅ So sánh giữa các kỳ (tháng này vs tháng trước)
- ✅ Phân tích theo tuần/tháng/quý/năm
- ✅ Báo cáo tổng hợp cho ban lãnh đạo

---

### 3. agg_inventory_item_analysis

#### Mục đích
Phân tích item theo 3 khía cạnh: Sử dụng nhiều, Tồn nhiều, Tồn lâu (tuổi vàng).

#### Cấu trúc dữ liệu

**Dimensions**:
- `item_no`: Mã item
- `warehouse_code`: Mã kho
- `location_code`: Mã vị trí

**Measures - Item sử dụng nhiều**:
- `total_stock_in_qty`: Tổng nhập (pcs)
- `total_stock_in_weight`: Tổng nhập (trọng lượng)
- `total_stock_in_24k_weight`: Tổng nhập (24K)
- `total_stock_out_qty`: Tổng xuất (pcs)
- `total_stock_out_weight`: Tổng xuất (trọng lượng)
- `total_stock_out_24k_weight`: Tổng xuất (24K)
- `total_usage_qty`: Tổng sử dụng = Nhập + Xuất (pcs)
- `total_usage_weight`: Tổng sử dụng (trọng lượng)
- `total_usage_24k_weight`: Tổng sử dụng (24K)
- `days_with_movement`: Số ngày có biến động

**Measures - Item tồn nhiều**:
- `avg_ending_qty`: Tồn trung bình (pcs)
- `max_ending_qty`: Tồn tối đa (pcs)
- `avg_ending_weight`: Tồn trung bình (trọng lượng)
- `max_ending_weight`: Tồn tối đa (trọng lượng)
- `avg_ending_24k_weight`: Tồn trung bình (24K)
- `max_ending_24k_weight`: Tồn tối đa (24K)
- `days_with_inventory`: Số ngày có tồn kho

**Measures - Item tồn lâu (Tuổi vàng)**:
- `max_inventory_age_days`: Tuổi vàng tối đa (ngày)
- `avg_inventory_age_days`: Tuổi vàng trung bình (ngày)
- `total_inventory_age_days`: Tổng tuổi vàng (ngày)

**Ranking**:
- `rank_by_usage_qty`: Xếp hạng theo sử dụng (pcs)
- `rank_by_max_inventory_qty`: Xếp hạng theo tồn tối đa (pcs)
- `rank_by_max_age`: Xếp hạng theo tuổi vàng

#### Logic nghiệp vụ

1. **Item sử dụng nhiều**: Tính tổng nhập + xuất trong toàn bộ thời gian
2. **Item tồn nhiều**: Tính trung bình và tối đa tồn kho
3. **Tuổi vàng**: Tính số ngày tồn kho liên tục (từ khi có tồn đến khi hết tồn)
   - Sử dụng window function để xác định các period tồn kho liên tục
   - Tính tuổi vàng = số ngày trong period dài nhất

#### Use Cases trong Power BI
- ✅ Top items sử dụng nhiều nhất
- ✅ Top items tồn nhiều nhất
- ✅ Top items tồn lâu nhất (cần xử lý)
- ✅ Phân tích ABC (80/20 rule)
- ✅ Xác định items cần xử lý (tồn lâu, ít sử dụng)

---

## 🎨 Cấu trúc Báo cáo Power BI

### Tổng quan Dashboard

```
┌─────────────────────────────────────────────────────────┐
│  POWER BI INVENTORY DASHBOARD                            │
├─────────────────────────────────────────────────────────┤
│                                                           │
│  Page 1: Tổng quan Tồn kho                              │
│  Page 2: Tồn kho theo Kỳ                                 │
│  Page 3: Biến động Nhập/Xuất                            │
│  Page 4: Phân tích Tuổi vàng                            │
│  Page 5: Phân tích Item                                  │
│  Page 6: Tra cứu Chi tiết                                │
│                                                           │
└─────────────────────────────────────────────────────────┘
```

### Slicers chung (đặt ở tất cả các trang)

1. **Date Range Slicer**
   - Sử dụng `dim_date` table
   - Cho phép chọn: Ngày, Tuần, Tháng, Quý, Năm

2. **Warehouse Slicer**
   - Multi-select
   - Từ `fact_daily_stock.warehouse_code`

3. **Location Slicer**
   - Multi-select
   - Từ `fact_daily_stock.location_code`

4. **Item Slicer**
   - Searchable
   - Từ `fact_daily_stock.item_no`

---

## 📄 Hướng dẫn Xây dựng từng Trang

### Page 1: Tổng quan Tồn kho

#### Mục đích
Cung cấp cái nhìn tổng quan về tình hình tồn kho hiện tại.

#### Visuals

**1. KPI Cards (Top Row)**
```
┌──────────────┬──────────────┬──────────────┬──────────────┐
│ Tồn cuối     │ Tồn 24K      │ Nhập hôm nay │ Xuất hôm nay │
│ (PCS)        │ (gram)        │ (PCS)        │ (PCS)        │
└──────────────┴──────────────┴──────────────┴──────────────┘
```

- **Tồn cuối (PCS)**: 
  - Measure: `Total Ending Qty = SUM(fact_daily_stock[ending_qty])`
  - Filter: `trans_date = MAX(trans_date)`
  
- **Tồn 24K (gram)**:
  - Measure: `Total Ending 24K = SUM(fact_daily_stock[ending_24k_weight])`
  - Filter: `trans_date = MAX(trans_date)`

- **Nhập hôm nay**:
  - Measure: `Today Stock In = SUM(fact_daily_stock[stock_in_qty])`
  - Filter: `trans_date = TODAY()`

- **Xuất hôm nay**:
  - Measure: `Today Stock Out = SUM(fact_daily_stock[stock_out_qty])`
  - Filter: `trans_date = TODAY()`

**2. Line Chart - Xu hướng Tồn kho (30 ngày gần nhất)**
- **X-axis**: `trans_date` (Last 30 days)
- **Y-axis**: 
  - `Ending Qty` (PCS) - Line 1
  - `Ending 24K Weight` (gram) - Line 2
- **Legend**: None (dual axis)
- **Data**: `fact_daily_stock`

**3. Stacked Bar Chart - Tồn kho theo Kho**
- **X-axis**: `warehouse_code`
- **Y-axis**: `Ending Qty` (stacked by `location_code`)
- **Data**: `fact_daily_stock` (latest date)

**4. Donut Chart - Phân bổ Tồn kho theo Item (Top 10)**
- **Values**: `Ending Qty`
- **Legend**: `item_no` (Top 10 by value)
- **Data**: `fact_daily_stock` (latest date)

**5. Table - Top 10 Items tồn nhiều nhất**
- **Columns**: 
  - `item_no`
  - `warehouse_code`
  - `location_code`
  - `ending_qty` (PCS)
  - `ending_24k_weight` (gram)
- **Sort**: By `ending_qty` DESC
- **Data**: `fact_daily_stock` (latest date)

---

### Page 2: Tồn kho theo Kỳ

#### Mục đích
Báo cáo tồn đầu kỳ - nhập - xuất - tồn cuối kỳ theo các kỳ thời gian.

#### Visuals

**1. KPI Cards**
```
┌──────────────┬──────────────┬──────────────┬──────────────┐
│ Tồn đầu kỳ   │ Nhập kỳ      │ Xuất kỳ      │ Tồn cuối kỳ │
│ (PCS)        │ (PCS)        │ (PCS)        │ (PCS)        │
└──────────────┴──────────────┴──────────────┴──────────────┘
```

- Sử dụng `agg_inventory_period`
- Filter theo kỳ được chọn (tháng/quý/năm)

**2. Waterfall Chart - Tồn kho theo Kỳ**
- **Category**: `month_name_vi` hoặc `quarter_number`
- **Y-axis**: 
  - Start: `period_begin_qty`
  - Increase: `period_stock_in_qty` (green)
  - Decrease: `period_stock_out_qty` (red)
  - End: `period_ending_qty`
- **Data**: `agg_inventory_period`

**3. Matrix Table - Chi tiết theo Kỳ**
- **Rows**: `year_number`, `quarter_number`, `month_name_vi`
- **Columns**: 
  - Tồn đầu kỳ (PCS)
  - Nhập (PCS)
  - Xuất (PCS)
  - Tồn cuối kỳ (PCS)
  - Tồn đầu kỳ (24K)
  - Nhập (24K)
  - Xuất (24K)
  - Tồn cuối kỳ (24K)
- **Values**: Sum of respective measures
- **Data**: `agg_inventory_period`

**4. Comparison Chart - So sánh Kỳ**
- **X-axis**: `month_name_vi` (Last 6 months)
- **Y-axis**: 
  - `period_begin_qty` (Line 1)
  - `period_ending_qty` (Line 2)
  - `period_stock_in_qty` (Bar)
  - `period_stock_out_qty` (Bar)
- **Chart Type**: Combo Chart (Line + Clustered Column)
- **Data**: `agg_inventory_period`

**5. Table - Chi tiết theo Item và Kỳ**
- **Columns**:
  - `item_no`
  - `warehouse_code`
  - `location_code`
  - `month_name_vi`
  - `period_begin_qty`
  - `period_stock_in_qty`
  - `period_stock_out_qty`
  - `period_ending_qty`
- **Data**: `agg_inventory_period`
- **Drill-through**: To Page 6 (Chi tiết)

---

### Page 3: Biến động Nhập/Xuất

#### Mục đích
Theo dõi biến động nhập/xuất và trọng lượng vàng theo ngày.

#### Visuals

**1. Line Chart - Biến động Nhập/Xuất theo Ngày**
- **X-axis**: `trans_date` (Date hierarchy)
- **Y-axis**: 
  - `stock_in_qty` (Line - Green)
  - `stock_out_qty` (Line - Red)
- **Data**: `fact_daily_stock`

**2. Area Chart - Biến động Trọng lượng 24K**
- **X-axis**: `trans_date`
- **Y-axis**: 
  - `stock_in_24k_weight` (Area - Green)
  - `stock_out_24k_weight` (Area - Red)
- **Data**: `fact_daily_stock`

**3. Stacked Column Chart - Nhập/Xuất theo Tuần**
- **X-axis**: `week_range` (from `dim_date`)
- **Y-axis**: 
  - `stock_in_qty` (Stacked - Green)
  - `stock_out_qty` (Stacked - Red)
- **Data**: `fact_daily_stock` + `dim_date`

**4. Scatter Chart - Mối quan hệ Nhập/Xuất**
- **X-axis**: `stock_in_qty`
- **Y-axis**: `stock_out_qty`
- **Size**: `ending_qty`
- **Color**: `warehouse_code`
- **Data**: `fact_daily_stock`

**5. Table - Chi tiết Biến động**
- **Columns**:
  - `trans_date`
  - `item_no`
  - `warehouse_code`
  - `stock_in_qty`
  - `stock_out_qty`
  - `net_qty_change`
  - `stock_in_24k_weight`
  - `stock_out_24k_weight`
  - `net_24k_weight_change`
  - `out_in_qty_ratio_percent`
- **Data**: `fact_daily_stock`
- **Conditional Formatting**: 
  - `net_qty_change`: Green if > 0, Red if < 0
  - `out_in_qty_ratio_percent`: Traffic light (Green/Yellow/Red)

---

### Page 4: Phân tích Tuổi vàng

#### Mục đích
Phân tích tồn kho theo tuổi vàng (số ngày tồn kho liên tục).

#### Visuals

**1. KPI Cards**
```
┌──────────────┬──────────────┬──────────────┐
│ Max Tuổi     │ Avg Tuổi     │ Items tồn   │
│ vàng (ngày)  │ vàng (ngày)  │ > 90 ngày   │
└──────────────┴──────────────┴──────────────┘
```

**2. Histogram - Phân bổ Tuổi vàng**
- **X-axis**: `max_inventory_age_days` (Bins: 0-30, 31-60, 61-90, 91-180, >180)
- **Y-axis**: Count of items
- **Data**: `agg_inventory_item_analysis`

**3. Bar Chart - Top 20 Items tồn lâu nhất**
- **X-axis**: `item_no`
- **Y-axis**: `max_inventory_age_days`
- **Sort**: Descending
- **Data**: `agg_inventory_item_analysis`
- **Tooltip**: 
  - `avg_inventory_age_days`
  - `total_inventory_age_days`
  - `max_ending_qty`

**4. Scatter Chart - Tuổi vàng vs Tồn kho**
- **X-axis**: `max_inventory_age_days`
- **Y-axis**: `max_ending_qty`
- **Size**: `total_usage_qty`
- **Color**: `warehouse_code`
- **Data**: `agg_inventory_item_analysis`

**5. Table - Chi tiết Tuổi vàng**
- **Columns**:
  - `item_no`
  - `warehouse_code`
  - `location_code`
  - `max_inventory_age_days`
  - `avg_inventory_age_days`
  - `total_inventory_age_days`
  - `max_ending_qty`
  - `max_ending_24k_weight`
  - `rank_by_max_age`
- **Data**: `agg_inventory_item_analysis`
- **Filter**: `max_inventory_age_days > 90` (Items cần xử lý)

---

### Page 5: Phân tích Item

#### Mục đích
Theo dõi item sử dụng nhiều, item tồn nhiều và item tồn lâu.

#### Visuals

**1. Tab Navigation (3 tabs)**

**Tab 1: Item sử dụng nhiều**

- **Bar Chart - Top 20 Items sử dụng nhiều nhất**
  - **X-axis**: `item_no`
  - **Y-axis**: `total_usage_qty`
  - **Sort**: Descending
  - **Data**: `agg_inventory_item_analysis`

- **Table - Chi tiết Sử dụng**
  - **Columns**:
    - `item_no`
    - `warehouse_code`
    - `total_stock_in_qty`
    - `total_stock_out_qty`
    - `total_usage_qty`
    - `days_with_movement`
    - `rank_by_usage_qty`
  - **Data**: `agg_inventory_item_analysis`

**Tab 2: Item tồn nhiều**

- **Bar Chart - Top 20 Items tồn nhiều nhất**
  - **X-axis**: `item_no`
  - **Y-axis**: `max_ending_qty`
  - **Sort**: Descending
  - **Data**: `agg_inventory_item_analysis`

- **Table - Chi tiết Tồn kho**
  - **Columns**:
    - `item_no`
    - `warehouse_code`
    - `avg_ending_qty`
    - `max_ending_qty`
    - `avg_ending_24k_weight`
    - `max_ending_24k_weight`
    - `days_with_inventory`
    - `rank_by_max_inventory_qty`
  - **Data**: `agg_inventory_item_analysis`

**Tab 3: Item tồn lâu**

- **Bar Chart - Top 20 Items tồn lâu nhất**
  - **X-axis**: `item_no`
  - **Y-axis**: `max_inventory_age_days`
  - **Sort**: Descending
  - **Data**: `agg_inventory_item_analysis`

- **Table - Chi tiết Tuổi vàng**
  - **Columns**:
    - `item_no`
    - `warehouse_code`
    - `max_inventory_age_days`
    - `avg_inventory_age_days`
    - `total_inventory_age_days`
    - `max_ending_qty`
    - `rank_by_max_age`
  - **Data**: `agg_inventory_item_analysis`

**2. ABC Analysis Chart**
- **X-axis**: Cumulative % of items
- **Y-axis**: Cumulative % of value (ending_24k_weight)
- **Data**: `agg_inventory_item_analysis`
- **Calculation**: 
  - Sort by `max_ending_24k_weight` DESC
  - Calculate cumulative %
  - Classify: A (0-80%), B (80-95%), C (95-100%)

**3. Matrix - Cross Analysis**
- **Rows**: `item_no`
- **Columns**: 
  - Sử dụng nhiều (High/Medium/Low)
  - Tồn nhiều (High/Medium/Low)
  - Tồn lâu (High/Medium/Low)
- **Values**: Count
- **Data**: `agg_inventory_item_analysis`
- **Classification**:
  - Sử dụng nhiều: Based on `total_usage_qty` (Top 33% = High)
  - Tồn nhiều: Based on `max_ending_qty` (Top 33% = High)
  - Tồn lâu: Based on `max_inventory_age_days` (Top 33% = High)

---

### Page 6: Tra cứu Chi tiết

#### Mục đích
Bảng chi tiết tồn kho theo từng item để tra cứu.

#### Visuals

**1. Search Box**
- Slicer với search functionality
- Field: `item_no`

**2. Matrix Table - Chi tiết Tồn kho**
- **Rows**: 
  - `trans_date` (Date hierarchy: Year > Quarter > Month > Day)
  - `item_no`
  - `warehouse_code`
  - `location_code`
- **Columns**: 
  - Tồn đầu (PCS)
  - Nhập (PCS)
  - Xuất (PCS)
  - Tồn cuối (PCS)
  - Tồn đầu (24K)
  - Nhập (24K)
  - Xuất (24K)
  - Tồn cuối (24K)
  - Biến động ròng (PCS)
  - % Thay đổi
- **Values**: Sum/Average of respective measures
- **Data**: `fact_daily_stock`
- **Expand/Collapse**: Enable drill-down

**3. Table - Chi tiết đầy đủ**
- **Columns**: Tất cả columns từ `fact_daily_stock`
- **Data**: `fact_daily_stock`
- **Export**: Enable export to Excel
- **Filtering**: Enable all column filters

**4. Line Chart - Xu hướng Item được chọn**
- **X-axis**: `trans_date`
- **Y-axis**: 
  - `ending_qty` (Line 1)
  - `ending_24k_weight` (Line 2)
- **Filter**: Based on selection in Matrix
- **Data**: `fact_daily_stock`

---

## 📐 DAX Measures cần thiết

### Measures cho fact_daily_stock

```dax
-- Tồn cuối hiện tại
Total Ending Qty = 
CALCULATE(
    SUM(fact_daily_stock[ending_qty]),
    fact_daily_stock[trans_date] = MAX(fact_daily_stock[trans_date])
)

-- Tồn 24K hiện tại
Total Ending 24K = 
CALCULATE(
    SUM(fact_daily_stock[ending_24k_weight]),
    fact_daily_stock[trans_date] = MAX(fact_daily_stock[trans_date])
)

-- Nhập hôm nay
Today Stock In = 
CALCULATE(
    SUM(fact_daily_stock[stock_in_qty]),
    fact_daily_stock[trans_date] = TODAY()
)

-- Xuất hôm nay
Today Stock Out = 
CALCULATE(
    SUM(fact_daily_stock[stock_out_qty]),
    fact_daily_stock[trans_date] = TODAY()
)

-- Biến động ròng
Net Change = 
SUM(fact_daily_stock[net_qty_change])

-- Tỷ lệ xuất/nhập
Out In Ratio = 
DIVIDE(
    SUM(fact_daily_stock[stock_out_qty]),
    SUM(fact_daily_stock[stock_in_qty]),
    0
) * 100
```

### Measures cho agg_inventory_period

```dax
-- Tồn đầu kỳ
Period Begin Qty = 
SUM(agg_inventory_period[period_begin_qty])

-- Nhập kỳ
Period Stock In = 
SUM(agg_inventory_period[period_stock_in_qty])

-- Xuất kỳ
Period Stock Out = 
SUM(agg_inventory_period[period_stock_out_qty])

-- Tồn cuối kỳ
Period Ending Qty = 
SUM(agg_inventory_period[period_ending_qty])

-- So sánh với kỳ trước
Period Begin Previous = 
CALCULATE(
    [Period Begin Qty],
    PREVIOUSMONTH(dim_date[date])
)

-- % Thay đổi so với kỳ trước
Period Change % = 
DIVIDE(
    [Period Ending Qty] - [Period Begin Previous],
    [Period Begin Previous],
    0
) * 100
```

### Measures cho agg_inventory_item_analysis

```dax
-- Số items tồn > 90 ngày
Items Over 90 Days = 
CALCULATE(
    DISTINCTCOUNT(agg_inventory_item_analysis[item_no]),
    agg_inventory_item_analysis[max_inventory_age_days] > 90
)

-- Tuổi vàng trung bình
Avg Inventory Age = 
AVERAGE(agg_inventory_item_analysis[max_inventory_age_days])

-- Tuổi vàng tối đa
Max Inventory Age = 
MAX(agg_inventory_item_analysis[max_inventory_age_days])
```

---

## ✅ Best Practices

### 1. Data Model Relationships

```
dim_date (1) ──── (Many) fact_daily_stock
dim_date (1) ──── (Many) agg_inventory_period
dim_warehouse (1) ──── (Many) fact_daily_stock
dim_item (1) ──── (Many) fact_daily_stock
```

**Lưu ý**:
- Tạo dimension tables nếu chưa có
- Sử dụng star schema
- Đảm bảo relationships đúng (1-to-many)

### 2. Performance Optimization

- **Aggregations**: Sử dụng Aggregations cho `fact_daily_stock`
  - Aggregate by: `year`, `quarter`, `month`, `warehouse_code`
  - Measures: Sum of all quantity/weight measures

- **Incremental Refresh**: 
  - Chỉ refresh dữ liệu mới nhất
  - Sử dụng `trans_date` làm key

- **DirectQuery vs Import**:
  - `fact_daily_stock`: Import (nếu < 10M rows) hoặc DirectQuery
  - `agg_inventory_period`: Import (aggregated, nhỏ hơn)
  - `agg_inventory_item_analysis`: Import (aggregated, nhỏ hơn)

### 3. User Experience

- **Tooltips**: Thêm tooltips cho tất cả visuals
- **Drill-through**: Enable drill-through giữa các pages
- **Bookmarks**: Tạo bookmarks cho các views phổ biến
- **Buttons**: Thêm navigation buttons giữa các pages
- **Mobile Layout**: Tạo mobile-optimized layout

### 4. Security

- **Row-Level Security (RLS)**:
  - Filter by `warehouse_code` nếu cần
  - Filter by user role

### 5. Maintenance

- **Documentation**: 
  - Thêm descriptions cho tất cả measures
  - Document business logic
  - Maintain change log

- **Testing**:
  - Validate calculations
  - Test với edge cases
  - Performance testing

---

## 📝 Checklist Triển khai

### Phase 1: Setup
- [ ] Connect to data sources
- [ ] Create relationships
- [ ] Create base measures
- [ ] Setup slicers

### Phase 2: Page Development
- [ ] Page 1: Tổng quan
- [ ] Page 2: Tồn kho theo Kỳ
- [ ] Page 3: Biến động Nhập/Xuất
- [ ] Page 4: Phân tích Tuổi vàng
- [ ] Page 5: Phân tích Item
- [ ] Page 6: Tra cứu Chi tiết

### Phase 3: Enhancement
- [ ] Add tooltips
- [ ] Add drill-through
- [ ] Create bookmarks
- [ ] Optimize performance
- [ ] Mobile layout

### Phase 4: Testing & Deployment
- [ ] User acceptance testing
- [ ] Performance testing
- [ ] Security testing
- [ ] Deploy to production
- [ ] User training

---

## 🎯 Kết luận

Tài liệu này cung cấp hướng dẫn chi tiết để xây dựng báo cáo Power BI quản lý tồn kho vàng dựa trên 3 models:
- `fact_daily_stock`: Dữ liệu chi tiết theo ngày
- `agg_inventory_period`: Tổng hợp theo kỳ
- `agg_inventory_item_analysis`: Phân tích theo item

Với 6 pages báo cáo, người dùng có thể:
- ✅ Theo dõi tồn kho theo số lượng, trọng lượng thực, và 24K
- ✅ Phân tích tồn đầu/nhập/xuất/tồn cuối kỳ
- ✅ Theo dõi biến động nhập/xuất theo ngày
- ✅ Phân tích tuổi vàng
- ✅ Xác định items sử dụng nhiều, tồn nhiều, tồn lâu
- ✅ Tra cứu chi tiết tồn kho

**Happy Building! 🚀**

