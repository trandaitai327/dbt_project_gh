# Power BI Detail Tables Guide - Hướng dẫn sử dụng Shared Dataset

## 📋 Tổng quan

Tài liệu này hướng dẫn sử dụng các bảng chi tiết (detail tables) trong Power BI thông qua **Shared Dataset** để tránh phải import lại model và setup relationships trong mỗi dashboard.

---

## 🎯 Mục đích

Giải quyết vấn đề:
- ❌ Mỗi file PBIX phải import lại model và setup relationships
- ❌ Mất thời gian setup và maintain
- ❌ Khó đảm bảo consistency giữa các dashboards

Giải pháp:
- ✅ **Power BI Shared Dataset**: Tái sử dụng model đã setup sẵn
- ✅ **Comprehensive Detail Tables**: Chứa tất cả cột cần thiết, mỗi dashboard chỉ cần filter

---

## 📊 Cấu trúc Detail Tables

### 1. `khsx_detail_po` - PO Detail Table

**Mục đích**: Bảng chi tiết PO tổng hợp, chứa tất cả thông tin cần thiết cho mọi dashboard

**Nguồn dữ liệu**:
- `khsx_dim_order` (thông tin cơ bản PO)
- `khsx_fact_leadtime_order` (leadtime metrics)
- `khsx_fct_bag_summary` (aggregated bag info)
- `khsx_dim_customer` (customer info)

**Các cột chính**:

#### PO Basic Info
- `order_id` (Primary Key)
- `order_key`, `facility`, `order_type`, `lop`
- `production_line_id`, `production_line_name`, `group_order`

#### Customer Info
- `customer_code`, `customer_key`, `customer_name`
- `customer_type`, `province_code`, `contract_date`

#### PO Quantities
- `po_qty_adj`, `po_actual_qty`, `po_bag_count`
- `po_qty_cancel_adj`, `po_actual_wip_qty_adj`
- `po_actual_qty_packing_adj`, `po_actual_qty_invoice_adj`

#### PO Status
- `po_sync_status`, `po_casting_status`, `po_packing_status`, `po_packing_status_2`
- `is_order_in_bagheader`

#### PO Percentages
- `pct_packed`, `pct_invoice`, `pct_cancel`
- `pct_chua_sync_qty`, `pct_finding_tre_qty`, `pct_sx_tre_qty`
- `pct_casting_dung_han`, `pct_packing_early_qty`, etc.

#### PO Leadtime Metrics
- **F2L Leadtime**: `po_f2l_total_leadtime`, `po_f2l_plan_leadtime`, etc.
- **Weighted Average**: `po_weighted_avg_total_leadtime`, `po_weighted_avg_plan_leadtime`, etc.
- **Percentiles**: `po_leadtime_p50`, `po_leadtime_p75`, `po_leadtime_p90`, `po_leadtime_p95`

#### PO Dates
- `min_planned_date`, `min_finish_date`, `min_date_in_wip`
- `max_packing_date`, `max_invoice_date`
- **Date Keys**: `min_planned_date_key`, `min_finish_date_key`, `planned_date_key`, `packing_date_key`

#### Calculated Fields
- `remaining_days`, `remaining_days_range`
- `qty_po_range`, `diff_day_po`, `diff_day_po_range`
- `thoi_gian_nhan_don`, `thoi_gian_trong_sx`

---

### 2. `khsx_detail_bag` - Bag Detail Table

**Mục đích**: Bảng chi tiết Bag tổng hợp, chứa tất cả thông tin cần thiết

**Nguồn dữ liệu**:
- `khsx_dim_bag` (thông tin cơ bản bag - đã rất comprehensive)
- `khsx_fact_leadtime_bag` (leadtime metrics)
- `khsx_dim_tblitem` (item info)
- `khsx_dim_customer` (customer info)

**Các cột chính**:

#### Bag Basic Info
- `bag_number` (Primary Key)
- `bag_key`, `order_id`, `item_no`, `drawing_no`
- `catagory`, `customer_code`, `lop`

#### Customer & Item Info
- `customer_key`, `customer_name`, `customer_type`
- `item_key`, `item_name`, `kind_type`, `item_size`, `net_weight`

#### Bag Quantities
- `qty`, `qty_adj`, `actual_qty_adj`
- `qty_cancelled`, `qty_cancelled_adj`

#### Bag Status
- `bag_status`, `wc_name_adj`, `wc_name_group_adj`
- `department_name`, `department_name_wax`
- `sync_status`, `casting_status`, `packing_status`, `packing_status_2`

#### Bag Dates
- `planned_date`, `date_in_wip`, `casting_date_actual`
- `packing_date`, `invoice_date`, `finish_date`
- **Date Keys**: `planned_date_key`, `packing_date_key`, `invoice_date_key`, `casting_date_key`

#### Bag Leadtime Metrics
- `plan_leadtime_days`, `tsx_leadtime_days`, `xsx_leadtime_days`
- `wip_leadtime_days`, `packing_leadtime_days`
- `total_leadtime_days`, `total_leadtime_plan_invoice_days`
- `plan2packing_leadtime_bucket`

#### Bag Calculated Fields
- `diff_month_planning_packing`, `diff_month_planning_invoice`
- `production_duration_days`, `invoice_timing_category`
- `packing_vs_so_month_range`, `invoice_vs_plan_month_range`

#### Bag Missing/Issues
- `count_findings_missing`, `count_stones_missing`
- `qty_findings_missing`, `qty_stones_missing`

#### Bag Std Time
- `bag_std_time`, `bag_remain_std_time`, `bag_pass_std_time`, `wc_std_time`

---

### 3. `khsx_detail_baghistory` - BagHistory Detail Table

**Mục đích**: Bảng chi tiết BagHistory tổng hợp, chứa tất cả thông tin lịch sử bag qua các công đoạn

**Nguồn dữ liệu**:
- `khsx_fact_bag_process` (đã có sẵn - comprehensive)
- `khsx_dim_bag` (bag info để join)
- `khsx_dim_workcenter` (workcenter info)

**Các cột chính**:

#### BagHistory Basic Info
- `bag_history_key` (Primary Key: bag_number + bag_line)
- `bag_number`, `bag_line`, `bag_key`, `order_id`

#### Bag Info (joined)
- `item_no`, `drawing_no`, `customer_code`
- `planned_date`, `packing_date`, `invoice_date`, `finish_date`
- `catagory`, `lop`

#### Workcenter Info
- `wc_code`, `wc_name`, `wc_name_adj`, `wc_key`

#### Dates
- `date_in`, `date_out`, `duration_in_out`
- **Date Keys**: `date_in_key`, `date_out_key`

#### Quantities
- `qty`, `weight_in`, `weight_out`

#### Quality Metrics
- `reject_qty`, `reject_weight`
- `stone_qty`, `stone_weight`, `dust_weight`
- `stone_weight_ws`, `stone_reject`

#### Workers
- `worker_in`, `worker_out`, `for_worker`
- `worker_in_key`, `worker_out_key`, `for_worker_key`

#### Calculated Fields
- `is_current_wc` (TRUE if date_out IS NULL)
- `wc_sequence` (1, 2, 3, ... - sequence number per bag)

---

## 🚀 Setup Power BI Shared Dataset

### Bước 1: Tạo Master PBIX File

1. **Power BI Desktop** → Get Data → PostgreSQL database
2. **Import các bảng sau**:
   - ✅ `khsx_detail_po` (PO Detail)
   - ✅ `khsx_detail_bag` (Bag Detail)
   - ✅ `khsx_detail_baghistory` (BagHistory Detail)
   - ✅ `khsx_dim_date` (Date Dimension)
   - ✅ `khsx_dim_customer` (Customer Dimension - optional)
   - ✅ `khsx_dim_tblitem` (Item Dimension - optional)

### Bước 2: Setup Relationships

**Relationships cần setup**:

```
khsx_dim_date[date_key] (1) → khsx_detail_po[min_planned_date_key] (*)
khsx_dim_date[date_key] (1) → khsx_detail_po[min_finish_date_key] (*)
khsx_dim_date[date_key] (1) → khsx_detail_po[planned_date_key] (*)
khsx_dim_date[date_key] (1) → khsx_detail_po[packing_date_key] (*)

khsx_dim_date[date_key] (1) → khsx_detail_bag[planned_date_key] (*)
khsx_dim_date[date_key] (1) → khsx_detail_bag[packing_date_key] (*)
khsx_dim_date[date_key] (1) → khsx_detail_bag[invoice_date_key] (*)

khsx_dim_date[date_key] (1) → khsx_detail_baghistory[date_in_key] (*)

khsx_detail_po[order_id] (1) → khsx_detail_bag[order_id] (*)
khsx_detail_bag[bag_number] (1) → khsx_detail_baghistory[bag_number] (*)

khsx_dim_customer[customer_code] (1) → khsx_detail_po[customer_code] (*)
khsx_dim_customer[customer_code] (1) → khsx_detail_bag[customer_code] (*)

khsx_dim_tblitem[item_no] (1) → khsx_detail_bag[item_no] (*)
```

**Lưu ý**:
- Cross filter direction: **Single** (dimension filters fact)
- Make this relationship active: **Yes** (cho primary relationship)

### Bước 3: Publish to Power BI Service

1. **File** → **Publish to Power BI**
2. **Workspace**: Chọn workspace phù hợp
3. **Dataset name**: `Detail Tables Master Dataset`

### Bước 4: Configure Dataset Settings

1. **Power BI Service** → **Datasets** → `Detail Tables Master Dataset`
2. **Settings** → **Parameters**: Setup connection parameters (server, database)
3. **Settings** → **Scheduled Refresh**: Setup auto-refresh (daily/hourly)
4. **Settings** → **Endorsement**: Mark as "Promoted" hoặc "Certified" (nếu có)

---

## 📱 Sử dụng Shared Dataset trong Dashboards

### Cách 1: Power BI Desktop

1. **Get Data** → **Power BI datasets**
2. **Chọn**: `Detail Tables Master Dataset`
3. **Chọn tables cần dùng**: PO, Bag, BagHistory (hoặc tất cả)
4. **Load** → Build reports như bình thường

**Lợi ích**:
- ✅ Không cần import lại model
- ✅ Relationships đã được setup sẵn
- ✅ Tự động sync khi dataset refresh

### Cách 2: Power BI Service

1. **Create** → **Report from dataset**
2. **Chọn**: `Detail Tables Master Dataset`
3. **Build reports** trực tiếp trên Power BI Service

---

## 🎨 Best Practices

### 1. Filtering Strategy

**Mỗi dashboard chỉ cần filter trên các cột phù hợp**:

- **Dashboard A** (PO Analysis):
  - Filter: `customer_code`, `min_planned_date`, `po_packing_status`
  - Columns: PO info, leadtime metrics, status

- **Dashboard B** (Bag Analysis):
  - Filter: `order_id`, `packing_date`, `bag_status`
  - Columns: Bag info, leadtime metrics, missing/issues

- **Dashboard C** (BagHistory Analysis):
  - Filter: `bag_number`, `date_in`, `wc_name_adj`
  - Columns: Workcenter info, quality metrics, duration

**Không cần tạo nhiều views** - chỉ cần filter trong Power BI!

### 2. Column Selection

**Mỗi dashboard chỉ hiển thị columns cần thiết**:

1. **Hide unused columns** trong Power BI:
   - Right-click column → **Hide in report view**
   - Hoặc dùng **Field formatting** để ẩn columns không dùng

2. **Tạo views/materialized views trong dbt** (nếu cần subset cụ thể):
   ```sql
   -- Example: View chỉ cho PO dashboard
   CREATE VIEW khsx_detail_po_simple AS
   SELECT 
       order_id, customer_code, po_actual_qty, 
       po_weighted_avg_total_leadtime, po_packing_status
   FROM khsx_detail_po;
   ```

### 3. Performance Optimization

**Index các cột thường dùng để filter**:
- ✅ `order_id`, `bag_number`, `customer_code`
- ✅ `planned_date_key`, `packing_date_key`, `date_in_key`

**Sử dụng DirectQuery** (nếu data lớn):
- Settings → **Storage mode** → **DirectQuery**
- Luôn query real-time data, không load vào memory

**Incremental refresh** (cho historical data):
- Settings → **Incremental refresh**
- Store rows in the last: `365 days`
- Refresh rows in the last: `7 days`

### 4. DAX Measures

**Sử dụng DAX measures cho calculations phức tạp**:

```dax
// Example: Calculate average leadtime by customer
Avg Leadtime by Customer = 
CALCULATE(
    AVERAGE(khsx_detail_po[po_weighted_avg_total_leadtime]),
    ALLSELECTED(khsx_detail_po[customer_code])
)

// Example: Count bags with issues
Bags with Issues = 
CALCULATE(
    COUNTROWS(khsx_detail_bag),
    khsx_detail_bag[count_findings_missing] > 0 
        || khsx_detail_bag[count_stones_missing] > 0
)
```

---

## 📝 Examples

### Example 1: PO Dashboard

**Use Case**: Dashboard phân tích PO performance

**Tables cần dùng**:
- `khsx_detail_po` (primary)
- `khsx_dim_date` (for time filtering)
- `khsx_dim_customer` (for customer filtering)

**Filters**:
- `min_planned_date_key` (Last 12 months)
- `customer_code` (slicer)
- `po_packing_status` (slicer)

**Visuals**:
- KPI Cards: `po_actual_qty`, `po_weighted_avg_total_leadtime`
- Table: PO list với status, leadtime, quantities
- Chart: Leadtime trend over time

### Example 2: Bag Dashboard

**Use Case**: Dashboard phân tích Bag performance

**Tables cần dùng**:
- `khsx_detail_bag` (primary)
- `khsx_detail_po` (for drill-down to PO)
- `khsx_dim_date` (for time filtering)

**Filters**:
- `packing_date_key` (Last 30 days)
- `order_id` (slicer)
- `bag_status` (slicer)

**Visuals**:
- Table: Bag list với leadtime, status, missing issues
- Chart: Leadtime distribution by category
- Drill-through: From Bag → PO detail

### Example 3: BagHistory Dashboard

**Use Case**: Dashboard phân tích quy trình sản xuất

**Tables cần dùng**:
- `khsx_detail_baghistory` (primary)
- `khsx_detail_bag` (for bag info)
- `khsx_dim_date` (for time filtering)

**Filters**:
- `date_in_key` (Last 7 days)
- `bag_number` (slicer)
- `wc_name_adj` (slicer)

**Visuals**:
- Table: BagHistory với workcenter sequence, duration
- Chart: Average duration by workcenter
- Gantt Chart: Bag timeline through workcenters

---

## 🔄 Migration Plan

### Step 1: Identify Existing Dashboards

Liệt kê các dashboards hiện tại đang dùng detail tables:
- Dashboard A: PO detail
- Dashboard B: Bag detail
- Dashboard C: BagHistory detail

### Step 2: Test Migration

1. **Tạo test dashboard** từ Shared Dataset
2. **Verify data** và relationships
3. **Compare** với dashboard cũ (đảm bảo data giống nhau)

### Step 3: Rollout

1. **Migrate 1-2 dashboards** đầu tiên
2. **Get feedback** từ users
3. **Fix issues** nếu có
4. **Rollout to all dashboards**

---

## ✅ Checklist

### Setup Checklist
- [ ] Detail tables đã được tạo trong dbt
- [ ] Master PBIX file đã được tạo
- [ ] Relationships đã được setup
- [ ] Dataset đã được publish lên Power BI Service
- [ ] Refresh schedule đã được configure
- [ ] Documentation đã được tạo

### Usage Checklist
- [ ] Dashboard mới đã connect tới Shared Dataset
- [ ] Filters đã được setup đúng
- [ ] Visuals hiển thị đúng data
- [ ] Performance đạt yêu cầu
- [ ] Users đã được training

---

## 🆘 Troubleshooting

### Issue 1: Relationships không hoạt động

**Nguyên nhân**: Date keys không match

**Giải pháp**:
- Check format của date keys (phải là INT: YYYYMMDD)
- Verify relationships trong Power BI Desktop
- Check cross filter direction

### Issue 2: Data không sync

**Nguyên nhân**: Dataset chưa refresh

**Giải pháp**:
- Check refresh schedule trong Power BI Service
- Manual refresh nếu cần
- Check dbt models đã run chưa

### Issue 3: Performance chậm

**Nguyên nhân**: Data quá lớn hoặc thiếu indexes

**Giải pháp**:
- Add indexes cho các cột filter
- Sử dụng DirectQuery thay vì Import
- Filter data ở dbt level (tạo views với WHERE clause)

---

## 📚 References

- [Power BI Shared Datasets Documentation](https://docs.microsoft.com/en-us/power-bi/connect-data/service-datasets-understand)
- [dbt Documentation](https://docs.getdbt.com/)
- [Power BI Best Practices](https://docs.microsoft.com/en-us/power-bi/guidance/)

---

## 📞 Support

Nếu có vấn đề hoặc câu hỏi, liên hệ:
- Data Team: [contact info]
- Power BI Admin: [contact info]

---

**Last Updated**: [Date]
**Version**: 1.0
