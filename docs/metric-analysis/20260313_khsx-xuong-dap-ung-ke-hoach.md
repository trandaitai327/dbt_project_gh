# Phân Tích Yêu Cầu Chỉ Số: Xưởng đáp ứng Kế hoạch Sản xuất (KHSX)

**Báo cáo**: Dashboard 1 — Kế hoạch sản xuất mới  
**Đối tượng xem**: Ban Giám đốc khối sản xuất, Phòng Kế hoạch sản xuất, Trưởng xưởng / Tổ trưởng  
**Mục đích ra quyết định**: Đánh giá mức độ hoàn thành kế hoạch sản xuất của từng xưởng/tổ trong kỳ; phát hiện điểm nghẽn trong dây chuyền để can thiệp nhân lực, tăng ca, hoặc điều phối tiến độ  
**Ngày phân tích**: 2026-03-13  
**Trạng thái**: Draft

---

## Bối cảnh quy trình sản xuất

Để hiểu đúng các chỉ số, cần nắm cấu trúc 2 giai đoạn chính:

```
SO (Kinh doanh)
    ↓ Plan SX
PO / Bag (đơn sản xuất)
    ↓
┌─────────────────────────────────────────────────────────────────────┐
│  GIAI ĐOẠN TSX (Tiền sản xuất)                                      │
│  ├── Xưởng Đúc  → tạo ra phần kim loại đúc (nhẫn, vòng, lắc)       │
│  └── Xưởng HTJ  → tạo ra Finding (bi, châu, khóa, khoen...)         │
│         ↓ Đồng bộ Finding (Sync): gộp hàng Đúc + Finding vào 1 bag  │
└─────────────────────────────────────────────────────────────────────┘
    ↓ (bag đã có đủ hàng Đúc + Finding)
┌─────────────────────────────────────────────────────────────────────┐
│  GIAI ĐOẠN XSX (Xưởng sản xuất chính)                               │
│  Filling → Setting (đính đá) → Assembling → Polishing → Finishing   │
└─────────────────────────────────────────────────────────────────────┘
    ↓ Packing → Invoice → Giao cho KD
```

**Nguồn dữ liệu cốt lõi cho nhóm II:**
- `BagHistory` / `khsx_stg_baghistory` — lịch sử từng công đoạn mỗi bag đi qua
- `khsx_wc_quan_ly_tien_do` — mapping `wc_name` → nhóm công đoạn (`wc_name_group`)
- `fact_productivity` — giờ làm kế hoạch và thực tế của từng nhân viên/tổ/ngày
- `khsx_dim_bag` — trạng thái tổng hợp của từng bag: `sync_status`, `casting_status`, `packing_status`, `wc_name_group_adj`, `finding_in_actual`, `finding_out_actual`
- `khsx_fact_productivity_department` — tổng hợp kế hoạch vs thực tế theo xưởng/ngày

---

## Bảng tổng quan 6 chỉ số

| # | Tên chỉ số | Loại biểu đồ | Nguồn chính | Model mart hiện có |
|---|---|---|---|---|
| 1 | Tỷ lệ hoàn thành KHSX | KPI Card + Line + Bar kép | `fact_productivity` + `khsx_dim_bag` | `khsx_fact_productivity_department` |
| 2 | Tỷ lệ HTKHSX theo từng xưởng | Horizontal Bar (so sánh) | `fact_productivity` + `khsx_dim_bag` | `khsx_fact_productivity_department` |
| 3 | Tỷ lệ HTKHSX theo từng tổ | Bar Chart theo tổ | `fact_productivity` | `fact_productivity` |
| 4 | Số lượng packing theo tháng nhận đơn | Clustered Bar (KH vs Thực) | `tblPacking` + `OrderDetail` | `khsx_dim_bag`, `khsx_stg_tblpacking` |
| 5 | Số lượng hàng trong từng công đoạn | Stacked Bar / Treemap | `BagHistory` | `khsx_dim_bag` |
| 6 | Thời gian đồng bộ Finding & In-Out HTJ | Box Plot + Bar | `BagHistory` (Finding events) | `khsx_dim_bag` |

---

---

## CHỈ SỐ 1 — Tỷ lệ hoàn thành KHSX (Toàn khối)

### Bước 1 — Câu hỏi chỉ số trả lời

```
Tên chỉ số : Tỷ lệ hoàn thành KHSX
Câu hỏi   : Trong từng ngày/tuần/tháng, tổng sản lượng thực tế mà toàn bộ
             xưởng sản xuất hoàn thành (out khỏi Polishing) so với tổng sản
             lượng kế hoạch (dự kiến out trong ngày đó theo finish_date của PO)
             là bao nhiêu %?
             → Chỉ số KPI cấp khối sản xuất: SX đang chạy đúng kế hoạch không?
Đơn vị    : % (tỷ lệ hoàn thành) + Số cái (KH và Thực tế)
Chiều xem : Theo ngày/tuần/tháng, theo giai đoạn (XSX và TSX riêng biệt)
```

**Hai loại KHSX cần theo dõi song song:**

| Loại | Giai đoạn | KH (mẫu số) | Thực tế (tử số) |
|---|---|---|---|
| KHSX-XSX | Xưởng SX chính (Polishing out) | `out_xsx_target` = SUM(qty_adj) GROUP BY `finish_date_key` | `total_qty_adj_xsx_out` = SUM(qty khi `polishing_date_key` = ngày đó) |
| KHSX-TSX | Tiền SX / Đúc (Casting out) | `out_tsx_target` = SUM(qty_adj) GROUP BY `casting_date_target_key` | `total_qty_adj_tsx_out` = SUM(qty khi `waiting_casting_date_key` = ngày đó) |

> **Lưu ý nghiệp vụ quan trọng**: KHSX ở đây là KH được suy ra từ **ngày dự kiến hoàn thành của PO** (`finish_date` cho XSX, `casting_date_target` cho TSX), **không phải** một file kế hoạch sản xuất riêng biệt. Tức là mỗi ngày, "kế hoạch" = tổng sản lượng các bag mà hệ thống dự kiến sẽ hoàn thành ngày đó.

### Bước 2 — Biểu đồ đề xuất & Sample Data

#### 2.1 Loại biểu đồ

```
Loại biểu đồ đề xuất : KPI Card (tỷ lệ %) + Clustered Bar Chart kép (KH vs Thực tế)
                       + Line Chart (tỷ lệ % theo thời gian) + Target line (100%)
Lý do chọn           : KPI Card cho tổng quan nhanh. Clustered Bar kép giúp BOD
                       thấy ngay chênh lệch tuyệt đối giữa KH và thực tế.
                       Line Chart trend cho thấy KHSX đang cải thiện hay xấu đi.
                       → Chart Chooser: Comparison + Trend → Clustered Bar + Line.
                       → Data Viz Principles: Title mang thông điệp rõ ràng
                         "Tháng 2: XSX hoàn thành 60.78% KHSX, cần tăng tốc".
Trục X               : thang_nam / ngay (MM/YYYY hoặc DD/MM)
Trục Y (Bar)         : qty_kh (cột xanh đậm) và qty_thuc_te (cột xanh lá)
Trục Y2 (Line)       : ty_le_hoan_thanh (%)
Target line          : 100%
```

#### 2.2 Sample Data

| thang_nam | qty_kh_xsx | qty_thuc_te_xsx | ty_le_xsx | qty_kh_tsx | qty_thuc_te_tsx | ty_le_tsx |
|-----------|------------|-----------------|-----------|------------|-----------------|-----------|
| 10/2025   | 280000     | 246400          | 88.0%     | 95000      | 87400           | 92.0%     |
| 11/2025   | 270000     | 221400          | 82.0%     | 92000      | 79120           | 86.0%     |
| 12/2025   | 290000     | 193490          | 66.7%     | 98000      | 70560           | 72.0%     |
| 01/2026   | 275000     | 235950          | 85.8%     | 93000      | 85560           | 92.0%     |
| 02/2026   | 278000     | 168854          | 60.7%     | 94000      | 68820           | 73.2%     |

> **Power BI Setup**: Axis = `thang_nam`, Clustered Bar Values = `qty_kh_xsx` + `qty_thuc_te_xsx`, Line Values = `ty_le_xsx`, Page-level slicer = giai đoạn (XSX / TSX)

### Bước 3 — Công thức tính

#### 3.1 Công thức cơ sở
```
-- Giai đoạn XSX (Xưởng sản xuất chính - Polishing)
qty_kh_xsx      = SUM(actual_qty_adj) GROUP BY department_name, finish_date
                  -- Sản lượng các bag dự kiến hoàn thành Polishing ngày đó
qty_thuc_te_xsx = SUM(qty_adj_xsx_out) GROUP BY department_name, polishing_date
                  -- Sản lượng thực tế đã qua Polishing ngày đó
ty_le_hoan_thanh_xsx = qty_thuc_te_xsx / qty_kh_xsx

-- Giai đoạn TSX (Tiền sản xuất - Casting)
qty_kh_tsx      = SUM(actual_qty_adj) WHERE not_casting=0
                  GROUP BY department_name_wax, casting_date_target
qty_thuc_te_tsx = SUM(qty_adj_tsx_out)
                  GROUP BY department_name_wax, waiting_casting_date
ty_le_hoan_thanh_tsx = qty_thuc_te_tsx / qty_kh_tsx
```

#### 3.2 Tổng hợp theo chiều
```
- Theo ngày    : GROUP BY efficiency_date / polishing_date / waiting_casting_date
- Theo tuần    : GROUP BY DATE_TRUNC('week', date)
- Theo tháng   : GROUP BY TO_CHAR(date, 'MM/YYYY')
- Toàn khối    : SUM(tất cả department) cho kỳ báo cáo
```

#### 3.3 Business rules
```
- KHSX-XSX: Loại trừ bag nội bộ (is_bag_noi_bo = 'Y')
- KHSX-TSX: Loại trừ not_casting=1 (hàng không qua đúc), is_order_mf=1, is_serve_casting=1
- Ngày quy đổi: ngày 25 trở đi tính vào tháng sau (đã có trong fact_productivity)
- Năng suất giờ = total_actualtime / total_targettime (từ fact_productivity, không phải qty)
```

### Bước 4 — Nguồn dữ liệu

#### 4.1 Bảng nguồn
| Tên bảng / Model | Cột cần dùng | Vai trò |
|---|---|---|
| `khsx_dim_bag` | `actual_qty_adj`, `finish_date`, `polishing_date_key`, `casting_date_target_key`, `waiting_casting_date_key`, `department_name`, `department_name_wax`, `qty_adj_xsx_out`, `qty_adj_tsx_out`, `not_casting`, `is_order_mf`, `is_serve_casting` | Tính KH và thực tế theo bag |
| `fact_productivity` | `efficiency_date`, `department_name`, `total_targettime`, `total_actualtime`, `total_stdtime`, `total_giolam`, `total_noptime` | Tính tỷ lệ hoàn thành theo giờ làm (cấp nhân viên/tổ/ngày) |

#### 4.2 Đánh giá khả thi
```
✅ Đủ dữ liệu : Model khsx_fact_productivity_department đã tổng hợp đủ:
                - out_xsx_target / total_qty_adj_xsx_out (cấp department × ngày)
                - out_tsx_target / total_qty_adj_tsx_out (cấp department × ngày)
                - total_targettime / total_gio_lam_cua_to (từ fact_productivity)
                Đây là model trực tiếp cho chỉ số này.
```

### Bước 5 — Data Model / Logic Transform

#### 5.1 Mart layer (đã có — dùng trực tiếp)
```sql
-- Model: khsx_fact_productivity_department
-- Grain: 1 dòng = 1 department_name × 1 efficiency_date
-- Đã có: out_xsx_target, total_qty_adj_xsx_out (KH và thực tế XSX)
--        out_tsx_target, total_qty_adj_tsx_out (KH và thực tế TSX)
--        total_gio_lam_cua_to (giờ kế hoạch), total_actualtime (qua fact_productivity)
-- Power BI tự tính:
--   ty_le_hoan_thanh_xsx = SUM(total_qty_adj_xsx_out) / SUM(out_xsx_target)
--   ty_le_hoan_thanh_tsx = SUM(total_qty_adj_tsx_out) / SUM(out_tsx_target)
```

#### 5.2 Tác động model
```
- Model cần tạo mới  : KHÔNG — dùng trực tiếp khsx_fact_productivity_department
- Lưu ý Power BI     : Cần tính tỷ lệ bằng DIVIDE(SUM(actual), SUM(target))
                       KHÔNG dùng AVG(tỷ lệ từng ngày) vì sẽ sai
```

### Bước 6 — Đánh giá chỉ số

**Ưu điểm**
- KPI tổng hợp cấp khối, dễ đọc, phù hợp cho báo cáo BGĐ
- Hai chiều XSX và TSX giúp phân biệt điểm nghẽn ở giai đoạn nào

**Nhược điểm / Hạn chế**
- KH = dựa trên `finish_date` trong PO — không phải "kế hoạch sản xuất" từ phòng kế hoạch, mà là deadline ngày giao hàng. Nếu bag nào có finish_date xa thì KHSX tháng này thấp giả
- Không phân biệt được "không hoàn thành vì chậm" hay "không hoàn thành vì đơn bị cancel/dời lịch"

**Rủi ro**
- Tỷ lệ > 100% có thể xảy ra nếu bag hoàn thành sớm hơn kế hoạch — không nhất thiết là tốt nếu làm sai thứ tự ưu tiên
- Cần đọc kết hợp với chỉ số #4 (packing theo tháng nhận đơn) để hiểu context

**Chỉ số bổ sung đề xuất**
- Năng suất (cái/giờ) = qty_thuc_te / total_gio_lam để phân tích hiệu suất nhân lực
- % bag trễ theo công đoạn (chỉ số #5) để drill-down nguyên nhân

---

---

## CHỈ SỐ 2 — Tỷ lệ hoàn thành KHSX của từng xưởng

### Bước 1 — Câu hỏi chỉ số trả lời

```
Tên chỉ số : Tỷ lệ hoàn thành KHSX của từng xưởng
Câu hỏi   : Trong kỳ báo cáo, mỗi xưởng (department_name) hoàn thành được
             bao nhiêu % sản lượng kế hoạch của mình?
             Xưởng nào đang chậm nhất và cần can thiệp?
Đơn vị    : % (tỷ lệ hoàn thành) + Số cái (KH và Thực tế) mỗi xưởng
Chiều xem : Theo xưởng (department_name), theo tháng/tuần
```

### Bước 2 — Biểu đồ đề xuất & Sample Data

#### 2.1 Loại biểu đồ

```
Loại biểu đồ đề xuất : Clustered Bar Chart kép (KH vs Thực tế) nhóm theo xưởng
                       + Line trên mỗi nhóm = tỷ lệ %
Lý do chọn           : COMPARISON giữa nhiều xưởng. Clustered Bar kép cho thấy
                       cả chênh lệch tuyệt đối (bao nhiêu cái thiếu) lẫn tỷ lệ %.
                       Sắp xếp xưởng theo tỷ lệ tăng dần → xưởng kém nhất hiện đầu.
                       → Chart Chooser: Comparison (between categories).
                       → Tránh Stacked Bar vì mất đi tính so sánh giữa xưởng.
Trục X               : ten_xuong (department_name)
Trục Y               : qty_kh và qty_thuc_te (cột đôi)
Màu                  : Cột KH = xanh đậm; Cột Thực tế = xanh lá nếu ≥ 80%, đỏ nếu < 80%
```

#### 2.2 Sample Data

| ten_xuong      | qty_kh   | qty_thuc_te | ty_le_ht |
|----------------|----------|-------------|----------|
| Tổ Nhẫn        | 45000    | 42750       | 95.0%    |
| Tổ Lắc tay     | 38000    | 34580       | 91.0%    |
| Tổ Bông tai    | 32000    | 26560       | 83.0%    |
| Tổ Dây chuyền  | 41000    | 30340       | 74.0%    |
| Tổ Mặt dây     | 28000    | 17080       | 61.0%    |

> **Power BI Setup**: Axis = `ten_xuong`, Clustered Bar = `qty_kh` (đậm) + `qty_thuc_te` (lá), Sort theo `ty_le_ht` tăng dần, Tooltips = số cái chênh lệch

### Bước 3 — Công thức tính

#### 3.1 Công thức (grain: 1 dòng = 1 xưởng × 1 kỳ)
```
-- XSX
qty_kh_xuong      = SUM(out_xsx_target)        GROUP BY department_name, [kỳ]
qty_thuc_te_xuong = SUM(total_qty_adj_xsx_out) GROUP BY department_name, [kỳ]
ty_le_xuong       = qty_thuc_te_xuong / qty_kh_xuong

-- TSX (Đúc - tổng hợp theo xưởng Wax/TSX)
qty_kh_tsx_xuong      = SUM(out_tsx_target)        GROUP BY department_name_wax, [kỳ]
qty_thuc_te_tsx_xuong = SUM(total_qty_adj_tsx_out) GROUP BY department_name_wax, [kỳ]
```

#### 3.2 Tổng hợp
```
- Theo xưởng + tháng: GROUP BY department_name, TO_CHAR(efficiency_date, 'MM/YYYY')
- Heatmap xưởng × tháng: matrix trong Power BI với conditional formatting
```

#### 3.3 Business rules
```
- department_name cho XSX: từ khsx_stg_bag_department (dựa vào Polishing worker)
- department_name_wax cho TSX: từ khsx_stg_bag_department_wax
- Các xưởng không làm TSX (is_serve_casting=1, is_order_mf=1) được loại trừ
  khỏi KH-TSX nhưng vẫn tính trong KH-XSX
```

### Bước 4 — Nguồn dữ liệu

#### 4.1 Bảng nguồn
| Model | Cột cần dùng | Vai trò |
|---|---|---|
| `khsx_fact_productivity_department` | `department_name`, `efficiency_date_key`, `out_xsx_target`, `total_qty_adj_xsx_out`, `out_tsx_target`, `total_qty_adj_tsx_out` | KH và thực tế cấp xưởng × ngày |

#### 4.2 Đánh giá khả thi
```
✅ Đủ dữ liệu : khsx_fact_productivity_department đã GROUP BY department_name × efficiency_date
                Chỉ cần aggregate lên tháng trong Power BI.
⚠️ Cần xác nhận: department_name ở đây là tên xưởng (Tổ Nhẫn, Tổ Lắc...) hay
                  tên phòng ban? Có trùng với line_name trong OrderDetail không?
```

> ❓ **Cần xác nhận**: `department_name` trong `fact_productivity` có mapping 1-1 với `line_name` trong `OrderDetail` không? Hay tên gọi khác nhau?

### Bước 5 — Data Model / Logic Transform

```sql
-- Dùng trực tiếp khsx_fact_productivity_department
-- Grain: 1 dòng = 1 department_name × 1 efficiency_date_key
-- Power BI aggregate: GROUP BY department_name, tháng
-- Tính: DIVIDE(SUM(total_qty_adj_xsx_out), SUM(out_xsx_target))
```

### Bước 6 — Đánh giá chỉ số

**Ưu điểm**: Xác định ngay xưởng nào là bottleneck trong kỳ → can thiệp có mục tiêu  
**Nhược điểm**: department_name xác định theo người làm Polishing — 1 bag có thể có nhiều người từ nhiều tổ → có thể overlap  
**Rủi ro**: Xưởng nhỏ (ít đơn) có variance cao. Xưởng mới (tuyển thêm người) sẽ có KH tăng đột biến → tỷ lệ tạm thời thấp giả

---

---

## CHỈ SỐ 3 — Tỷ lệ hoàn thành KHSX của từng tổ

### Bước 1 — Câu hỏi chỉ số trả lời

```
Tên chỉ số : Tỷ lệ hoàn thành KHSX của từng tổ
Câu hỏi   : Trong kỳ báo cáo, mỗi tổ sản xuất hoàn thành được bao nhiêu %
             giờ làm kế hoạch (total_targettime)? Tổ nào đang có hiệu suất
             cao/thấp nhất trong cùng một xưởng?
             → Drill-down từ xưởng (#2) xuống cấp tổ để tìm tổ cụ thể cần hỗ trợ.
Đơn vị    : % (tỷ lệ giờ thực tế / giờ kế hoạch) + Năng suất (cái/giờ)
Chiều xem : Theo tổ (production_line_name), theo xưởng, theo tháng
```

> **Tại sao dùng giờ thay vì số cái?** Ở cấp tổ, một tổ có thể làm nhiều loại sản phẩm khác nhau trong ngày. Giờ làm (targettime vs actualtime) là thước đo công bằng hơn vì đã quy đổi qua stdtime (giờ chuẩn/cái).

### Bước 2 — Biểu đồ đề xuất & Sample Data

#### 2.1 Loại biểu đồ

```
Loại biểu đồ đề xuất : Clustered Bar Chart kép (giờ KH vs giờ thực tế)
                       nhóm theo tổ, màu nhóm theo xưởng
                       + Scatter Plot (giờ thực tế × năng suất cái/giờ) để
                       phân tích hiệu suất từng tổ
Lý do chọn           : Bar kép cho phép đọc nhanh tổ nào thiếu giờ.
                       Scatter Plot thể hiện RELATIONSHIP: tổ nào làm nhiều giờ
                       nhưng năng suất thấp → cần điều tra quy trình.
                       → Chart Chooser: Comparison (Bar) + Relationship (Scatter).
Trục X (Bar)         : ten_to (production_line_name)
Trục Y (Bar)         : total_targettime (KH) và total_actualtime (Thực tế)
Scatter X            : total_gio_lam (giờ làm tổng)
Scatter Y            : nang_suat (cái/giờ = total_qty / total_gio_lam)
Màu Scatter          : department_name (xưởng)
```

#### 2.2 Sample Data

| ten_xuong      | ten_to  | gio_kh   | gio_thuc_te | ty_le_ht | nang_suat_cai_gio |
|----------------|---------|----------|-------------|----------|--------------------|
| Tổ Nhẫn        | Tổ 1    | 1250     | 1225        | 98.0%    | 1.72               |
| Tổ Nhẫn        | Tổ 2    | 1180     | 1098        | 93.1%    | 1.65               |
| Tổ Lắc tay     | Tổ 3    | 1320     | 1241        | 94.0%    | 1.55               |
| Tổ Lắc tay     | Tổ 4    | 1290     | 975         | 75.6%    | 1.40               |
| Tổ Mặt dây     | Tổ 5    | 980      | 588         | 60.0%    | 1.38               |

> **Power BI Setup (Bar)**: Axis = `ten_to`, Values = `gio_kh` + `gio_thuc_te`, Legend group = `ten_xuong`  
> **Power BI Setup (Scatter)**: X = `total_gio_lam`, Y = `nang_suat_cai_gio`, Legend = `ten_xuong`, Size = `total_qty`

### Bước 3 — Công thức tính

#### 3.1 Công thức cơ sở (grain: 1 dòng = 1 tổ × 1 ngày)
```
gio_kh        = SUM(total_targettime)   -- giờ kế hoạch (total_giolam - total_noptime)
gio_thuc_te   = SUM(total_actualtime)   -- giờ thực tế (total_stdtime + objective - subjective)
ty_le_hoan_thanh = gio_thuc_te / gio_kh

nang_suat     = SUM(total_qty) / SUM(total_giolam)
                -- total_qty: số sản phẩm làm được trong ngày

-- Chỉ tính nhân viên không phải tổ trưởng/tổ phó
-- WHERE efficiency = 'TÍNH NĂNG SUẤT' AND is_leader = 0
```

#### 3.2 Tổng hợp
```
- Theo tổ + tháng: GROUP BY production_line_name, department_name, TO_CHAR(efficiency_date, 'MM/YYYY')
- Trend tổ theo thời gian: GROUP BY production_line_name, efficiency_date
```

### Bước 4 — Nguồn dữ liệu

#### 4.1 Bảng nguồn
| Model | Cột cần dùng | Vai trò |
|---|---|---|
| `fact_productivity` | `efficiency_date`, `department_name`, `production_line_name`, `total_targettime`, `total_actualtime`, `total_qty`, `total_giolam`, `is_leader` | Giờ KH và thực tế cấp tổ × ngày |

#### 4.2 Đánh giá khả thi
```
✅ Đủ dữ liệu : fact_productivity đã có production_line_name (tên tổ),
                department_name (tên xưởng), totaltime.
                Chỉ cần aggregate lên tháng trong Power BI.
```

### Bước 5 — Data Model

```sql
-- Dùng trực tiếp fact_productivity
-- Filter: efficiency = 'TÍNH NĂNG SUẤT' AND is_leader = 0
-- GROUP BY production_line_name, department_name, efficiency_date
-- Aggregate trong Power BI theo tháng
```

### Bước 6 — Đánh giá

**Ưu điểm**: Granular nhất — xác định đúng tổ cần hỗ trợ  
**Nhược điểm**: Giờ làm là proxy cho sản lượng — tổ làm hàng đơn giản (stdtime thấp) sẽ cần nhiều giờ hơn để đạt cùng target stdtime → không so sánh công bằng giữa tổ làm hàng khó và dễ  
**Rủi ro**: Ngày lễ/nghỉ phép làm total_targettime giảm → tỷ lệ tăng giả tạo

---

---

## CHỈ SỐ 4 — Số lượng packing theo tháng nhận đơn

### Bước 1 — Câu hỏi chỉ số trả lời

```
Tên chỉ số : Số lượng packing theo tháng nhận đơn
Câu hỏi   : Trong tháng này, sản lượng packing thực tế (số cái đã đóng gói)
             của các đơn được nhận vào tháng nào?
             → Giúp phân tích: SX đang packing hàng "đúng tháng" hay đang
             packing hàng tồn đọng từ các tháng trước? Nếu nhiều packing
             của tháng cũ → tháng hiện tại đang bị nợ đọng cao.
Đơn vị    : Số cái (qty_adj, đã quy đổi bộ ×4)
Chiều xem : Theo tháng nhận đơn (planned_date/customer_date),
             theo tháng packing (packing_date) — ma trận cohort
```

### Bước 2 — Biểu đồ đề xuất & Sample Data

#### 2.1 Loại biểu đồ

```
Loại biểu đồ đề xuất : Stacked Bar Chart (cohort analysis)
                       Trục X = tháng packing (khi hàng ra chuyền)
                       Stack = tháng nhận đơn (màu theo cohort tháng)
Lý do chọn           : COMPOSITION — xem cấu thành sản lượng packing theo
                       cohort tháng nhận đơn. Cho thấy "nợ đọng" trực quan:
                       nếu tháng 3 packing chủ yếu màu của tháng 1 → nợ đọng lớn.
                       → Chart Chooser: Composition over time → Stacked Bar.
                       → Tham chiếu Data Viz Principles: mỗi màu = 1 cohort,
                         tối đa 5-6 cohort để không "Skittles effect".
Trục X               : thang_packing (MM/YYYY từ packing_date)
Trục Y               : qty_packing_adj
Màu/Stack            : thang_nhan_don (MM/YYYY từ planned_date hoặc customer_date)
```

#### 2.2 Sample Data

| thang_packing | thang_nhan_don | qty_packing_adj |
|---------------|----------------|-----------------|
| 03/2026       | 01/2026        | 15200           |
| 03/2026       | 02/2026        | 38500           |
| 03/2026       | 03/2026        | 22800           |
| 02/2026       | 12/2025        | 8900            |
| 02/2026       | 01/2026        | 42000           |
| 02/2026       | 02/2026        | 16100           |

*(Nhận xét: Tháng 3 đang packing chủ yếu hàng tháng 2 và tháng 1 → backlog lớn)*

> **Power BI Setup**: Axis = `thang_packing`, Values = `qty_packing_adj`, Legend = `thang_nhan_don` (Stacked Bar)

### Bước 3 — Công thức tính

#### 3.1 Công thức (grain: 1 dòng = 1 bag)
```
qty_packing_adj = SUM(actual_qty_adj)
                  WHERE packing_date IS NOT NULL
                  GROUP BY
                    TO_CHAR(packing_date, 'MM/YYYY')    AS thang_packing,
                    TO_CHAR(planned_date, 'MM/YYYY')    AS thang_nhan_don
```

#### 3.2 Business rules
```
- Dùng planned_date làm mốc "tháng nhận đơn" (= ngày PO được plan vào SX)
  hoặc customer_date nếu muốn theo góc nhìn KD
- Loại trừ bag nội bộ (is_bag_noi_bo = 'Y')
- Loại trừ bag bị cancel hoàn toàn (qty_cancelled = qty)
```

### Bước 4 — Nguồn dữ liệu

#### 4.1 Bảng nguồn
| Model | Cột cần dùng | Vai trò |
|---|---|---|
| `khsx_dim_bag` | `bag_number`, `actual_qty_adj`, `packing_date`, `planned_date`, `customer_date`, `is_bag_noi_bo` | Cohort packing |

#### 4.2 Đánh giá khả thi
```
✅ Đủ dữ liệu : khsx_dim_bag đã có packing_date và planned_date (từ OrderDetail)
                customer_date (từ join khsx_dim_sales_order)
⚠️ Cần xác nhận: Tháng nhận đơn dùng planned_date (ngày SX nhận PO) hay
                  customer_date (ngày KD tạo SO)? Ý nghĩa khác nhau:
                  - planned_date: phân tích hiệu suất SX
                  - customer_date: phân tích từ góc độ cam kết KD
```

> ❓ **Cần xác nhận**: "Tháng nhận đơn" trong chỉ số này là tháng KD tạo SO (`customer_date`) hay tháng SX nhận PO vào plan (`planned_date`)?

### Bước 5 — Data Model

```sql
-- Dùng trực tiếp khsx_dim_bag
-- Aggregate trong Power BI:
--   Cohort: TO_CHAR(planned_date, 'MM/YYYY') = thang_nhan_don
--   Timeline: TO_CHAR(packing_date, 'MM/YYYY') = thang_packing
-- Filter: packing_date IS NOT NULL AND is_bag_noi_bo = 'N'
```

### Bước 6 — Đánh giá

**Ưu điểm**: Phân tích cohort trực quan — thấy ngay "nợ đọng" từ tháng nào  
**Nhược điểm**: Không cho biết lý do nợ đọng (thiếu nhân lực? vật tư? hay đơn lớn tự nhiên kéo dài?)  
**Rủi ro**: Tháng nhận nhiều đơn lớn → packing rải qua nhiều tháng tiếp theo → cohort "dày" nhưng không phải vấn đề

---

---

## CHỈ SỐ 5 — Số lượng hàng nằm trong từng công đoạn (WIP)

### Bước 1 — Câu hỏi chỉ số trả lời

```
Tên chỉ số : Số lượng hàng nằm trong từng công đoạn
Câu hỏi   : Tại thời điểm hiện tại, có bao nhiêu sản lượng (số cái) đang
             nằm chờ tại từng công đoạn trong dây chuyền sản xuất?
             Công đoạn nào đang tích tụ hàng nhiều nhất (bottleneck)?
             → WIP snapshot: phát hiện điểm ứ đọng để điều phối nhân lực
             và vật tư kịp thời.
Đơn vị    : Số cái (actual_qty_adj, đã quy đổi bộ ×4)
Chiều xem : Theo công đoạn (wc_name_group_adj), theo xưởng, real-time/daily
```

**Danh sách công đoạn theo thứ tự dây chuyền** (từ `khsx_wc_quan_ly_tien_do`):

| Nhóm công đoạn | Giai đoạn |
|---|---|
| 1. PLAN | Pre-production |
| 2. PREPARATION | TSX |
| 3. WAX / 3.1 WAX SET | TSX |
| 5. ORDER MF | TSX |
| 6. CASTING | TSX (Xưởng Đúc) |
| 6.1 SPRUE | TSX |
| 7. SYNC 1 / 7. SYNC 2 | TSX → XSX (đồng bộ Finding) |
| 8. FILLING | XSX |
| 9. CST | XSX |
| 10. DIA CUT | XSX |
| 11. SETTING | XSX |
| 12. ASSEMBLING | XSX |
| 13. POLISHING | XSX |
| 14. FINISHING | XSX |
| 15. ISSUES | Tạm dừng |
| 16. PACKING | Hoàn thành |

### Bước 2 — Biểu đồ đề xuất & Sample Data

#### 2.1 Loại biểu đồ

```
Loại biểu đồ đề xuất : Horizontal Bar Chart (sắp xếp theo thứ tự công đoạn)
                       + Treemap (nếu muốn thấy tỷ trọng %)
Lý do chọn           : COMPARISON giữa công đoạn. Horizontal Bar sắp xếp theo
                       thứ tự công đoạn (1→16) cho thấy luồng hàng di chuyển.
                       Màu conditional: đỏ = công đoạn có trễ hạn nhiều nhất.
                       Treemap cho phép thấy nhanh công đoạn nào chiếm nhiều WIP nhất.
                       → Data Viz Principles: Declutter, chỉ highlight điểm bất thường.
Trục X               : qty_wip (số cái đang nằm)
Trục Y               : cong_doan (wc_name_group_adj, theo thứ tự 1→16)
Màu                  : Xanh = đúng tiến độ; Cam = cần theo dõi; Đỏ = trễ hạn
```

#### 2.2 Sample Data

| cong_doan          | qty_wip | pct_tre_han | trang_thai |
|--------------------|---------|-------------|------------|
| 2. PREPARATION     | 1200    | 18.0%       | Đúng hạn   |
| 3. WAX             | 3400    | 45.0%       | Cần theo dõi |
| 6. CASTING         | 8500    | 62.0%       | **Trễ hạn**  |
| 7. SYNC 1          | 4200    | 71.0%       | **Trễ hạn**  |
| 8. FILLING         | 2100    | 28.0%       | Đúng hạn   |
| 11. SETTING        | 5600    | 55.0%       | Cần theo dõi |
| 13. POLISHING      | 3800    | 38.0%       | Đúng hạn   |

> **Power BI Setup**: Y Axis = `cong_doan` (sort theo order), X Axis = `qty_wip`, Color = `trang_thai`, Tooltips = `pct_tre_han`

### Bước 3 — Công thức tính

#### 3.1 Công thức (grain: snapshot theo ngày, 1 dòng = 1 bag hiện tại)
```
-- WIP tại thời điểm hiện tại
qty_wip = SUM(actual_qty_adj)
          WHERE is_in_bagheader = 'WIP'            -- bag chưa packing
            AND bag_status NOT IN ('6. Cancel', '5. Đã suất Invoice')
          GROUP BY wc_name_group_adj               -- công đoạn hiện tại của bag

-- Trang thái tiến độ: từ cột trang_thai_tien_do_wc trong khsx_dim_bag
--   '1.Sớm', '2.Đúng hạn', '3.Trễ hạn'
pct_tre_han = SUM(CASE WHEN trang_thai_tien_do_wc = '3.Trễ hạn' THEN actual_qty_adj ELSE 0 END)
              / SUM(actual_qty_adj)
              GROUP BY wc_name_group_adj
```

#### 3.2 Tổng hợp
```
- Snapshot hiện tại (real-time): không cần GROUP BY ngày, lấy trực tiếp từ khsx_dim_bag
- Trend WIP theo ngày: cần snapshot hàng ngày (cần append history nếu muốn trend)
- Theo xưởng + công đoạn: GROUP BY department_name, wc_name_group_adj
```

#### 3.3 Business rules
```
- WIP = bag có is_in_bagheader = 'WIP' (chưa packing, chưa cancel)
- Bag ở '5. ORDER MF' và '7. SYNC' thuộc giai đoạn chờ Đúc/Finding → highlight riêng
- Loại trừ bag nội bộ (is_bag_noi_bo = 'Y')
- Loại trừ bag ở trạng thái '15. ISSUES' (hàng tạm dừng) — hoặc hiện riêng
```

### Bước 4 — Nguồn dữ liệu

#### 4.1 Bảng nguồn
| Model | Cột cần dùng | Vai trò |
|---|---|---|
| `khsx_dim_bag` | `bag_number`, `actual_qty_adj`, `is_in_bagheader`, `wc_name_group_adj`, `trang_thai_tien_do_wc`, `bag_status`, `department_name`, `is_bag_noi_bo` | WIP snapshot cấp bag |

#### 4.2 Đánh giá khả thi
```
✅ Đủ dữ liệu : khsx_dim_bag đã có wc_name_group_adj (công đoạn hiện tại),
                trang_thai_tien_do_wc (đúng hạn/trễ hạn), is_in_bagheader.
                Đây là snapshot real-time — mỗi lần refresh Power BI sẽ
                phản ánh trạng thái mới nhất.
⚠️ Không có history: Nếu cần trend WIP theo ngày cần snapshot hàng ngày
                      (hiện tại chưa có incremental WIP history table).
```

### Bước 5 — Data Model

```sql
-- Dùng trực tiếp khsx_dim_bag (snapshot real-time)
-- Filter: is_in_bagheader = 'WIP' AND is_bag_noi_bo = 'N'
--         AND bag_status NOT IN ('6. Cancel', '5. Đã suất Invoice')
-- GROUP BY: wc_name_group_adj, department_name
-- Aggregate: SUM(actual_qty_adj) AS qty_wip
-- Conditional: trang_thai_tien_do_wc để phân màu
```

#### Đề xuất thêm (nếu cần trend WIP):
```sql
-- Tên model mới: khsx_snapshot_wip_daily
-- Materialized: incremental (append-only)
-- Logic: mỗi ngày chạy, INSERT snapshot của khsx_dim_bag với snapshot_date = current_date
-- Cho phép: trend WIP theo ngày, phát hiện ngày hàng tích tụ nhiều
```

### Bước 6 — Đánh giá

**Ưu điểm**: Trực quan nhất về bottleneck — thấy ngay hàng đang "kẹt" ở đâu  
**Nhược điểm**: Chỉ là snapshot real-time — không biết WIP tích tụ từ bao giờ  
**Rủi ro**: Công đoạn Casting tự nhiên luôn có WIP lớn vì là bottleneck về thời gian → đừng nhầm với vấn đề (cần so sánh với benchmark trung bình)

---

---

## CHỈ SỐ 6 — Thời gian đồng bộ Finding & Thời gian In-Out khâu Finding (HTJ)

### Bước 1 — Câu hỏi chỉ số trả lời

```
Tên chỉ số : Thời gian đồng bộ Finding và thời gian In-Out khâu Finding
Câu hỏi   : Đây thực ra là 2 câu hỏi liên quan:

  Câu hỏi A (Đồng bộ Finding):
    Từ khi bag vào HTJ (finding_in_actual) đến khi hoàn thành Finding
    (finding_out_actual) mất bao nhiêu ngày?
    → Thời gian HTJ xử lý finding cho một bag = leadtime khâu Finding.

  Câu hỏi B (Gap Đúc - Finding):
    Giữa ngày Đúc hoàn thành (casting_date_actual) và ngày Finding
    vào sync (finding_in_actual), khoảng cách là bao nhiêu ngày?
    → Gap dương (Đúc xong trước, chờ Finding): hàng Đúc nằm chờ.
    → Gap âm (Finding xong trước, chờ Đúc): Finding nằm chờ Đúc.
    → Gap = 0: lý tưởng, đồng bộ hoàn hảo.

  Câu hỏi C (Trạng thái sync real-time):
    Hiện tại có bao nhiêu bag đang ở trạng thái 'Chưa Sync', 'Finding-Trễ',
    'SX-Trễ', 'Finding-Đúng hạn'? Phân bổ như thế nào?

Đơn vị    : Ngày (cho A và B) + Số cái (cho C)
Chiều xem : Theo loại hàng, theo KH, theo tháng nhận đơn
```

**Giải thích thêm về `sync_status` hiện có trong `khsx_dim_bag`:**

| sync_status | Ý nghĩa |
|---|---|
| `Chưa Sync` | Finding chưa vào (`finding_in_actual IS NULL`) |
| `Finding - Đúng hạn` | Finding vào đúng/trước hạn VÀ ra đúng/trước hạn (`finding_in ≤ sync_date_target` và `finding_out ≤ sync_date_target`) |
| `Finding - Trễ` | Finding vào đúng hạn nhưng ra trễ (còn đang xử lý quá lâu trong HTJ) |
| `SX - Trễ` | Finding vào trễ hơn sync_date_target (HTJ chậm) |

### Bước 2 — Biểu đồ đề xuất & Sample Data

#### 2.1 Loại biểu đồ — Câu hỏi A (Leadtime HTJ)

```
Loại biểu đồ đề xuất : Box Plot theo loại hàng (catagory)
Lý do chọn           : Leadtime là DISTRIBUTION — P50/P75/P90 theo loại hàng
                       giúp xác định loại hàng nào HTJ xử lý lâu nhất.
                       Box Plot hiển thị median, variance, outlier rõ ràng.
                       → Chart Chooser: Distribution → Box Plot.
Trục X               : loai_hang (catagory)
Trục Y               : htj_leadtime_days (finding_out - finding_in)
```

#### 2.2 Biểu đồ — Câu hỏi B (Gap Đúc vs Finding)

```
Loại biểu đồ đề xuất : Bar Chart (histogram của gap) + KPI Card (avg gap)
Lý do chọn           : DISTRIBUTION của gap — Bar Chart phân phối cho thấy
                       bao nhiêu bag có gap ≤ 0, 1-3 ngày, 4-7 ngày, >7 ngày.
                       KPI Card cho biết gap trung bình toàn kỳ.
                       → Gap trung bình lớn → HTJ cần được tăng tốc hoặc Đúc
                         cần được làm chậm lại để đồng bộ.
Trục X               : gap_bracket (0, 1-3, 4-7, >7, <0 ngày)
Trục Y               : qty_bag (số bag trong mỗi bracket)
```

#### 2.3 Biểu đồ — Câu hỏi C (Sync status real-time)

```
Loại biểu đồ đề xuất : Donut Chart (4 trạng thái, ≤ 5 phần) + KPI Cards
Lý do chọn           : COMPOSITION của 4 trạng thái → Donut Chart phù hợp
                       vì chỉ có 4 phần, mỗi phần đại diện một hành động khác nhau.
                       → Data Viz Principles: Pie/Donut OK khi < 5 phần,
                         sắp xếp theo clockwise từ lớn nhất.
Phần                 : Chưa Sync (xám), Finding-Đúng hạn (xanh), Finding-Trễ (cam), SX-Trễ (đỏ)
```

#### 2.4 Sample Data — Câu hỏi A & B

| bag_number  | loai_hang  | finding_in  | finding_out | htj_leadtime | casting_done | gap_duc_finding |
|-------------|-----------|-------------|-------------|--------------|--------------|-----------------|
| BAG-001     | Nhẫn       | 2026-02-10  | 2026-02-14  | 4            | 2026-02-12   | +2              |
| BAG-002     | Lắc tay    | 2026-02-08  | 2026-02-18  | 10           | 2026-02-06   | +2              |
| BAG-003     | Bông tai   | 2026-02-15  | 2026-02-16  | 1            | 2026-02-10   | +5              |
| BAG-004     | Dây chuyền | NULL        | NULL        | NULL         | 2026-02-14   | NULL (chờ HTJ)  |
| BAG-005     | Nhẫn       | 2026-02-20  | 2026-02-22  | 2            | 2026-02-25   | -3 (Finding xong trước)|

> **Power BI Setup (Box Plot A)**: Category = `loai_hang`, Values = `htj_leadtime`  
> **Power BI Setup (Bar B)**: Axis = `gap_bracket`, Values = `COUNT(bag_number)`  
> **Power BI Setup (Donut C)**: Values = `qty_wip`, Legend = `sync_status`

#### 2.5 Sample Data — Câu hỏi C (Sync Status)

| sync_status       | qty_bag | qty_adj | pct_total |
|-------------------|---------|---------|-----------|
| Chưa Sync         | 850     | 42500   | 48.0%     |
| Finding - Đúng hạn| 620     | 31000   | 35.0%     |
| Finding - Trễ     | 180     | 9000    | 10.0%     |
| SX - Trễ          | 125     | 6250    | 7.0%      |

### Bước 3 — Công thức tính

#### 3.1 Leadtime HTJ (Câu hỏi A)
```
htj_leadtime_days = finding_out_actual - finding_in_actual
                    (chỉ tính khi cả 2 không NULL)

Weighted Avg HTJ leadtime =
    SUM(htj_leadtime_days × actual_qty_adj)
    / SUM(actual_qty_adj WHERE finding_out IS NOT NULL)
    GROUP BY loai_hang / tháng nhận đơn
```

#### 3.2 Gap Đúc vs Finding (Câu hỏi B)
```
gap_duc_finding = finding_in_actual - casting_date_actual
                  (+ = Đúc xong trước Finding, hàng Đúc chờ Finding)
                  (- = Finding xong trước Đúc, Finding chờ Đúc)
                  (0 = lý tưởng)

Phân loại gap:
  gap_bracket = CASE
      WHEN gap < 0  THEN 'Finding trước Đúc'
      WHEN gap = 0  THEN '0 ngày (lý tưởng)'
      WHEN gap <= 3 THEN '1-3 ngày'
      WHEN gap <= 7 THEN '4-7 ngày'
      ELSE               '> 7 ngày (cần xử lý)'
  END
```

#### 3.3 Trạng thái sync real-time (Câu hỏi C)
```
-- Lấy trực tiếp từ khsx_dim_bag
sync_status IN ('Chưa Sync', 'Finding - Đúng hạn', 'Finding - Trễ', 'SX - Trễ')
qty = SUM(actual_qty_adj) WHERE is_in_bagheader = 'WIP'
GROUP BY sync_status
```

#### 3.4 Business rules
```
- finding_in_actual  = MIN(date_in  WHERE wc_name_adj = 'Serve Findings') per bag
- finding_out_actual = MAX(date_out WHERE wc_name_adj = 'Serve Findings') per bag
- casting_date_actual = MAX(date_out WHERE wc_name_adj = 'Cut carot')
                         OR MIN(date_in WHERE wc_name_adj = 'Serve Metal')
  (logic đã có trong khsx_dim_bag)
- Chỉ tính bag có is_bag_noi_bo = 'N' và origin = 'SalesOrder'
- Outlier: htj_leadtime > 30 ngày cần flag riêng (có thể rework nhiều lần)
```

### Bước 4 — Nguồn dữ liệu

#### 4.1 Bảng nguồn
| Model | Cột cần dùng | Vai trò |
|---|---|---|
| `khsx_dim_bag` | `bag_number`, `actual_qty_adj`, `finding_in_actual`, `finding_out_actual`, `casting_date_actual`, `sync_date_target`, `sync_status`, `catagory`, `customer_code`, `planned_date`, `is_in_bagheader`, `is_bag_noi_bo` | Tất cả metrics cho câu hỏi A, B, C |
| `khsx_stg_baghistory` | `bag_number`, `wc_name_adj`, `date_in`, `date_out` | Nếu cần chi tiết từng lần Finding (bag rework nhiều lần) |

#### 4.2 Đánh giá khả thi
```
✅ Đủ dữ liệu : khsx_dim_bag đã có finding_in_actual, finding_out_actual,
                casting_date_actual, sync_date_target, sync_status.
                Logic tính đã đủ để build cả 3 câu hỏi A, B, C.

⚠️ Gap nhỏ   : Leadtime HTJ (câu hỏi A) chưa có cột sẵn trong khsx_dim_bag —
                cần tính: finding_out_actual - finding_in_actual
                Gap Đúc-Finding (câu hỏi B): finding_in_actual - casting_date_actual
                → Có thể tính trực tiếp trong Power BI hoặc thêm vào khsx_dim_bag.

⚠️ Cần xác nhận: Bag bị rework Finding nhiều lần (finding_in > 1 lần trong BagHistory)?
                  Logic hiện tại lấy MIN(date_in) và MAX(date_out) — nếu bag vào
                  Finding 2 lần thì leadtime sẽ bị overcount.
```

> ❓ **Cần xác nhận**: Một bag có thể vào khâu Finding (HTJ) nhiều lần không (rework)? Nếu có, leadtime nên tính lần đầu hay tổng tất cả các lần?

### Bước 5 — Data Model / Logic Transform

#### 5.1 Mart layer (đề xuất thêm cột vào `khsx_dim_bag` hoặc tạo model phụ)

```sql
-- Thêm vào khsx_dim_bag (hoặc tạo khsx_fact_finding_leadtime riêng):
htj_leadtime_days = finding_out_actual - finding_in_actual,
gap_duc_finding   = finding_in_actual - casting_date_actual,
gap_bracket       = CASE
    WHEN finding_in_actual IS NULL THEN 'Chưa Finding'
    WHEN gap_duc_finding < 0  THEN 'Finding trước Đúc'
    WHEN gap_duc_finding = 0  THEN '0 ngày'
    WHEN gap_duc_finding <= 3 THEN '1-3 ngày'
    WHEN gap_duc_finding <= 7 THEN '4-7 ngày'
    ELSE '>7 ngày'
END
```

#### 5.2 Tạo model phụ (nếu muốn trend lịch sử)
```sql
-- Tên model đề xuất: khsx_fact_finding_sync (nếu cần phân tích chi tiết)
-- Grain: 1 dòng = 1 bag_number có finding event
-- Nguồn: khsx_stg_baghistory WHERE wc_name_adj = 'Serve Findings'
-- Phân tích: leadtime từng lần, số lần vào Finding (count rework)
```

#### 5.3 Tác động model
```
- Model cần sửa nhỏ : Thêm 2 cột (htj_leadtime_days, gap_duc_finding) vào khsx_dim_bag
                      Hoặc để Power BI tính (đơn giản hơn nếu không cần aggregate)
- Model cần tạo mới : khsx_fact_finding_sync (optional, chỉ cần nếu muốn drill-down lịch sử)
```

### Bước 6 — Đánh giá chỉ số

**Ưu điểm**
- Đây là chỉ số độc đáo và có giá trị cao — trực tiếp giải quyết vấn đề điều phối giữa Đúc và HTJ
- Gap âm (Finding xong trước) → HTJ đang chờ Đúc → cần xúc tiến Đúc
- Gap dương lớn → Đúc đang chờ Finding → cần xúc tiến HTJ

**Nhược điểm / Hạn chế**
- `finding_in_actual` = MIN(date_in) — không tính rework, có thể không phản ánh đúng nếu Finding phải làm lại
- Gap tính được chỉ khi cả Đúc và Finding đã hoàn thành — không áp dụng cho WIP hiện tại

**Rủi ro ra quyết định**
- Nếu gap trung bình 3 ngày nhưng variance cao (P90 = 15 ngày) → một số bag bị tắc nghẽn nghiêm trọng không nhìn thấy qua trung bình
- Cần đọc kết hợp chỉ số #5 (WIP ở công đoạn SYNC) để biết tình trạng hiện tại

**Chỉ số bổ sung**
- Số bag có `sync_status = 'SX - Trễ'` theo KH / xưởng HTJ → xác định loại hàng nào HTJ hay bị trễ
- Trend gap_duc_finding theo tháng → xem cải thiện hay không

---

---

## Tóm tắt Data Model cần xây dựng

| Model | Loại | Phụ thuộc | Ghi chú |
|---|---|---|---|
| `khsx_fact_productivity_department` | ✅ Đã có | `fact_productivity`, `khsx_dim_bag` | Core chỉ số #1, #2, #3 |
| `fact_productivity` | ✅ Đã có | `stg_productivity_factory` | Cấp tổ (#3) |
| `khsx_dim_bag` | ✅ Đã có | `khsx_stg_orderdetail`, `khsx_stg_baghistory` | Core #4, #5, #6 |
| `khsx_dim_bag` (thêm cột) | 🔧 Cần bổ sung | — | Thêm `htj_leadtime_days`, `gap_duc_finding` cho #6 |
| `khsx_snapshot_wip_daily` | 🆕 Tùy chọn | `khsx_dim_bag` | Trend WIP theo ngày cho #5 (nếu cần) |
| `khsx_fact_finding_sync` | 🆕 Tùy chọn | `khsx_stg_baghistory` | Phân tích chi tiết Finding rework cho #6 (nếu cần) |

---

## Câu hỏi cần xác nhận với người dùng

1. **Định nghĩa KHSX (#1, #2, #3)**: KHSX ở đây là sản lượng suy ra từ `finish_date` của PO (deadline giao hàng), hay có file/bảng kế hoạch riêng từ phòng Kế hoạch?
2. **department_name mapping (#2, #3)**: `department_name` trong `fact_productivity` có tương ứng 1-1 với tên xưởng trong `line_name` của `OrderDetail` không?
3. **Tháng nhận đơn (#4)**: Dùng `planned_date` (ngày SX nhận PO) hay `customer_date` (ngày KD tạo SO)?
4. **Rework Finding (#6)**: Bag có thể vào khâu Finding (HTJ) nhiều lần không? Leadtime nên tính tổng hay chỉ lần đầu?
5. **Target hoàn thành KHSX (#1, #2, #3)**: BGĐ đặt target bao nhiêu %? (dashboard hiện tại đề cập 60.78% đang thấp — target là 80% hay 100%?)
6. **Gap bình thường là bao nhiêu (#6)**: Theo nghiệp vụ, gap Đúc - Finding bao nhiêu ngày là chấp nhận được? Threshold để flag màu đỏ?
