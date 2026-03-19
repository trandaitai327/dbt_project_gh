# Phân Tích Yêu Cầu Chỉ Số: Dashboard Đáp Ứng Kinh Doanh

**Báo cáo**: Kế hoạch đáp ứng Kinh doanh  
**Đối tượng xem**: BOD, Trưởng phòng Kinh doanh, Trưởng phòng Sản xuất  
**Mục đích ra quyết định**: Theo dõi khả năng đáp ứng đơn hàng từ phía sản xuất so với kế hoạch kinh doanh đề ra; xác định xưởng/tổ nào đang trễ hạn và nguyên nhân để can thiệp kịp thời  
**Ngày phân tích**: 2026-03-12  
**Trạng thái**: Draft

---

## Bảng tổng quan 10 chỉ số

| # | Tên chỉ số | Loại biểu đồ | Nguồn chính | Model mart hiện có |
|---|---|---|---|---|
| 1 | Sản lượng ĐH theo KH của KD | Clustered Bar / Line | `tblFollowCustomerOrder` | `khsx_dim_sales_order` |
| 2 | Sản lượng ĐH đã nhận được của KD | KPI Card + Bar | `tblFollowCustomerOrder` | `khsx_dim_sales_order` |
| 3 | Tỷ lệ đáp ứng ĐH cho KD | KPI Card + Line | `OrderDetail` + `tblFollowCustomerOrder` | `khsx_fct_bag_summary` |
| 4 | Tỷ lệ đáp ứng ĐH của từng xưởng | Bar Chart (horizontal) | `OrderDetail` + `BagHeader` | `khsx_dim_bag` |
| 5 | Tỷ lệ đáp ứng ĐH của từng tổ | Bar Chart (horizontal) | `OrderDetail` + `BagHeader` | `khsx_dim_bag` |
| 6 | Leadtime SX và giao hàng SO–Packing | Box Plot / Line | `OrderHeader` + `OrderDetail` + Packing | `khsx_fact_leadtime_order` |
| 7 | Số lượng invoice | KPI Card + Bar | `tblInvoice` | `khsx_stg_tblinvoice` |
| 8 | Số lượng sản xuất packing | KPI Card + Bar | `tblPacking` | `khsx_stg_tblpacking` |
| 9 | Nguyên nhân không đáp ứng theo xưởng/tổ | Stacked Bar | `tblBagMissingComp` + `BagHeader` | `khsx_stg_tblBagMissingComp` |
| 10 | Chi tiết PO và KH bị trễ ĐH | Table/Matrix | `OrderDetail` + `tblFollowCustomerOrder` | `khsx_dim_bag`, `khsx_fct_bag_summary` |

---

---

## CHỈ SỐ 1 — Sản lượng ĐH theo KH của KD

### Bước 1 — Câu hỏi chỉ số trả lời

```
Tên chỉ số : Sản lượng ĐH theo KH của KD
Câu hỏi   : Trong từng ngày/tháng, KD đã đặt kế hoạch bao nhiêu sản lượng
             (qty_adj theo customer_date) và trong số đó bao nhiêu sản lượng
             đã được Sản xuất nhận vào PO (qty_orderdetail)?
             → Cho phép so sánh "KH kinh doanh" vs "SX đã nhận" để phát hiện
             sớm khi SX chưa plan hết volume KD yêu cầu.
Đơn vị    : Số cái (qty_adj, đã quy đổi bộ ×4)
Chiều xem : Theo ngày/tuần/tháng (customer_date), theo khách hàng, theo loại hàng
```

### Bước 2 — Biểu đồ đề xuất & Sample Data

#### 2.1 Loại biểu đồ

```
Loại biểu đồ đề xuất : Clustered Bar Chart (cột đôi) kết hợp Line (% đã nhận)
Lý do chọn           : Mục đích là COMPARISON giữa 2 giá trị: KH vs Thực nhận.
                       Clustered bar thể hiện trực quan chênh lệch theo từng kỳ.
                       Line phụ (trục Y2) thể hiện % nhận/KH để thấy xu hướng.
                       → Tránh stacked bar vì cần so sánh absolute value, không phải cấu thành.
                       → Tránh 3D (Data Viz Principles – Best Practices).
Trục X               : customer_date (theo tháng: MM/YYYY)
Trục Y (Primary)     : qty_adj (số lượng KH KD yêu cầu) và qty_orderdetail (SX đã nhận)
Trục Y (Secondary)   : % = qty_orderdetail / qty_adj
Màu                  : Cột xanh = KH KD; Cột cam = SX đã nhận; Line đỏ = % hoàn thành
```

#### 2.2 Sample Data

| thang_nam | qty_kh_kd | qty_sx_da_nhan | pct_nhan |
|-----------|-----------|----------------|----------|
| 01/2026   | 12500     | 11800          | 94.4%    |
| 02/2026   | 11000     | 9500           | 86.4%    |
| 03/2026   | 13200     | 10200          | 77.3%    |
| 04/2026   | 12800     | 0              | 0.0%     |
| 05/2026   | 11500     | 0              | 0.0%     |

> **Power BI Setup**: Axis = `thang_nam`, Values = `qty_kh_kd` + `qty_sx_da_nhan` (Clustered Bar), Line Values = `pct_nhan` (trục Y phụ)

### Bước 3 — Công thức tính

#### 3.1 Công thức cơ sở (grain: 1 dòng = 1 SO line)
```
qty_kh_kd       = SUM(qty_adj)          -- từ khsx_stg_followcustomerorder
qty_sx_da_nhan  = SUM(qty_orderdetail)  -- PO qty đã được plan vào SX
pct_nhan        = qty_sx_da_nhan / qty_kh_kd
```

#### 3.2 Tổng hợp theo chiều
```
- Theo tháng     : GROUP BY TO_CHAR(customer_date, 'MM/YYYY')
- Theo KH        : GROUP BY customer_code_clean
- Theo loại hàng : GROUP BY loai_hang
- KPI tổng thể   : SUM(qty_adj) cho kỳ báo cáo hiện tại
```

#### 3.3 Business rules
```
- qty_adj đã quy đổi loại hàng "Bộ" × 4 (logic đã có trong khsx_stg_followcustomerorder)
- Lọc customer_date thuộc kỳ báo cáo (ví dụ: tháng hiện tại ± N tháng trước)
- Loại trừ dòng cancel_date IS NOT NULL (đơn đã huỷ)
- so_progress: phân biệt "Đã Plan" vs "Chưa Plan" để highlight phần chưa vào SX
```

### Bước 4 — Nguồn dữ liệu

#### 4.1 Bảng nguồn
| Tên bảng nguồn | Cột cần dùng | Vai trò |
|---|---|---|
| `tblFollowCustomerOrder` (SO) | `CustomerOrderID`, `CustomerOrderLine`, `CustomerDate`, `CustomerCode`, `Qty`, `Planned`, `CancelDate`, `DrawingNo` | KH KD: sản lượng yêu cầu và ngày |
| `OrderDetail` (PO) | `CustomerOrderID`, `CustomerOrderLine`, `Qty`, `QtyCancelled` | SX đã nhận: sản lượng vào sản xuất |

#### 4.2 Đánh giá khả thi
```
✅ Đủ dữ liệu : Cả 2 bảng đã có trong sources_airbyte.yml và đã có staging model
                khsx_stg_followcustomerorder join với khsx_stg_orderdetail qua
                (customer_order_id, customer_order_line) — logic đã có sẵn trong
                khsx_dim_sales_order.
```

### Bước 5 — Data Model / Logic Transform

#### 5.1 Staging layer (đã có)
```sql
-- khsx_stg_followcustomerorder: đã clean, normalize customer_code, tính qty_adj, loai_hang
-- khsx_stg_orderdetail: đã join bagheader, packing, invoice; tính qty_adj, qty_cancelled_adj
```

#### 5.2 Mart layer (đề xuất dùng hoặc mở rộng)
```sql
-- Dùng: khsx_dim_sales_order (đã có)
-- Model này đã có: customer_order_id, qty_adj (KH KD), qty_orderdetail (SX nhận)
-- Chỉ cần aggregate lên Power BI:
--   - GROUP BY customer_date, customer_code, loai_hang
--   - Tính SUM(qty_adj) và SUM(qty_orderdetail)
-- Grain hiện tại: 1 dòng = 1 SO line (customer_order_id + customer_order_line)
```

#### 5.3 Tác động model
```
- Model cần tạo mới  : KHÔNG — dùng trực tiếp khsx_dim_sales_order
- Model cần bổ sung  : Cân nhắc thêm cột customer_date vào mart nếu cần filter theo kỳ
```

### Bước 6 — Đánh giá chỉ số

**Ưu điểm**
- So sánh trực tiếp plan của KD vs thực tế SX tiếp nhận → phát hiện sớm gap
- Phân tích được theo KH, loại hàng, kỳ thời gian

**Nhược điểm / Hạn chế**
- `qty_orderdetail = NULL` với SO chưa plan (so_progress = 'Chưa Plan') → chỉ số có thể thấp giả tạo do lag thời gian plan
- Không phản ánh được tiến độ SX sau khi nhận (chỉ biết SX "đã nhận" chứ chưa biết sẽ hoàn thành đúng hạn không)

**Rủi ro ra quyết định**
- Tỷ lệ "đã nhận" cao không đồng nghĩa SX sẽ hoàn thành đúng hạn → cần đọc kết hợp với chỉ số #3 (Tỷ lệ đáp ứng)
- SO mới nhập hôm nay chưa kịp plan → pct_nhan thấp ở tháng hiện tại là bình thường

**Chỉ số bổ sung**
- Chỉ số #2: Sản lượng ĐH đã nhận được (để thấy volume tuyệt đối)
- Chỉ số #3: Tỷ lệ đáp ứng (để thấy kết quả cuối cùng)

---

---

## CHỈ SỐ 2 — Sản lượng ĐH đã nhận được của KD

### Bước 1 — Câu hỏi chỉ số trả lời

```
Tên chỉ số : Sản lượng ĐH đã nhận được của KD
Câu hỏi   : Trong từng ngày/tháng, tổng sản lượng (số cái) mà Kinh doanh
             đã giao được cho khách hàng (invoice) là bao nhiêu?
             → Đây là volume thực sự "xuất cửa" theo góc nhìn của KD,
             phân biệt với sản xuất packing (chỉ số #8).
Đơn vị    : Số cái (invoice_qty_adj, đã quy đổi bộ ×4)
Chiều xem : Theo ngày/tháng (invoice_date), theo khách hàng, theo loại hàng
```

### Bước 2 — Biểu đồ đề xuất & Sample Data

#### 2.1 Loại biểu đồ

```
Loại biểu đồ đề xuất : KPI Card (tổng kỳ) + Bar Chart theo tháng
Lý do chọn           : KPI Card cho phép BOD đọc nhanh tổng volume.
                       Bar Chart theo tháng thể hiện COMPARISON xu hướng tăng/giảm.
                       Tránh Line Chart vì dữ liệu là tổng theo kỳ (discrete), không liên tục.
Trục X               : thang_nam (MM/YYYY)
Trục Y               : invoice_qty_adj (số cái đã invoice)
Màu                  : Một màu duy nhất (xanh lá), highlight bar cao nhất/thấp nhất
```

#### 2.2 Sample Data

| thang_nam | invoice_qty_adj | mom_change_pct |
|-----------|-----------------|----------------|
| 10/2025   | 9800            | —              |
| 11/2025   | 10500           | +7.1%          |
| 12/2025   | 8200            | -21.9%         |
| 01/2026   | 11200           | +36.6%         |
| 02/2026   | 9600            | -14.3%         |
| 03/2026   | 10100           | +5.2%          |

> **Power BI Setup**: Axis = `thang_nam`, Values = `invoice_qty_adj`, Tooltips = `mom_change_pct`

### Bước 3 — Công thức tính

#### 3.1 Công thức cơ sở (grain: 1 dòng = 1 bag được invoice)
```
invoice_qty_adj = SUM(invoice_qty_adj)  -- từ khsx_stg_tblinvoice
                -- Đã quy đổi: loại "Bộ" × 4, còn lại giữ nguyên
mom_change_pct  = (invoice_qty_adj[T] - invoice_qty_adj[T-1]) / invoice_qty_adj[T-1]
```

#### 3.2 Tổng hợp
```
- Theo tháng     : GROUP BY TO_CHAR(invoice_date, 'MM/YYYY')
- Theo KH        : GROUP BY customer (từ tblInvoice)
- Theo loại hàng : GROUP BY loai_hang
- Theo khách hàng và loại hàng: GROUP BY customer, loai_hang
```

#### 3.3 Business rules
```
- Dùng invoice_date (không phải packing_date) vì đây là ngày xuất hàng thực sự
- Loại trừ return_qty > 0 hoặc xử lý riêng hàng trả về
- Chỉ tính status_invoice = 'Đã xuất' (nếu có trường này)
```

### Bước 4 — Nguồn dữ liệu

#### 4.1 Bảng nguồn
| Tên bảng nguồn | Cột cần dùng | Vai trò |
|---|---|---|
| `tblInvoice` | `BagNumber`, `InvoiceDate`, `Qty`, `DrawingNo`, `Customer`, `ReturnQty`, `StatusInvoice` | Volume thực tế giao cho KH |

#### 4.2 Đánh giá khả thi
```
✅ Đủ dữ liệu : tblInvoice đã ingest (mssql__invoice) và có staging model
                khsx_stg_tblinvoice với invoice_qty_adj đã quy đổi.
⚠️ Cần xác nhận: Trường StatusInvoice có phân biệt hoá đơn bị huỷ không?
                  ReturnQty cần được trừ ra hay hiện thị riêng?
```

> ❓ **Câu hỏi cần xác nhận với user**: `status_invoice` có những giá trị nào? Hoá đơn bị trả về (`return_qty > 0`) có cần trừ khỏi sản lượng thực tế không?

### Bước 5 — Data Model / Logic Transform

#### 5.1 Staging layer (đã có)
```sql
-- khsx_stg_tblinvoice: đã có invoice_qty_adj (quy đổi bộ ×4), loai_hang, invoice_date
```

#### 5.2 Mart layer
```sql
-- Dùng: fact_invoice (đã có trong marts/) hoặc trực tiếp từ khsx_stg_tblinvoice
-- Nếu cần aggregate theo KH + tháng → Power BI tự aggregate
-- Grain: 1 dòng = 1 bag_number trong 1 invoice
```

#### 5.3 Tác động model
```
- Model cần tạo mới  : KHÔNG
- Model đề xuất dùng : khsx_stg_tblinvoice → aggregate trong Power BI
```

### Bước 6 — Đánh giá chỉ số

**Ưu điểm**
- Phản ánh volume thực tế "xuất cửa" của nhà máy cho KD
- Có thể split theo KH, loại hàng, tháng

**Nhược điểm / Hạn chế**
- Invoice date có thể trễ hơn packing_date (do quy trình xuất hoá đơn) → chỉ số lag so với thực tế sản xuất
- Không biết được phần SO nào chưa được invoice (không có mẫu số)

**Rủi ro**
- Volume invoice cao trong tháng có thể do giao hàng dồn từ tháng trước → không phản ánh hiệu suất tháng đó
- Cần đọc kết hợp với chỉ số #7 (số lượng invoice chứng từ) để cross-check

---

---

## CHỈ SỐ 3 — Tỷ lệ đáp ứng ĐH cho KD

### Bước 1 — Câu hỏi chỉ số trả lời

```
Tên chỉ số : Tỷ lệ đáp ứng ĐH cho KD
Câu hỏi   : Trong số các đơn hàng (SO line) mà KD yêu cầu giao đúng hạn
             (request_delivery_date), bao nhiêu % số lượng đã được packing/invoice
             đúng hoặc trước ngày đó?
             → Đây là chỉ số KPI cốt lõi phản ánh mức độ sản xuất thực hiện
             được cam kết với khách hàng.
Đơn vị    : % (tỷ lệ 0–100%)
Chiều xem : Theo ngày yêu cầu giao (request_delivery_date), theo tháng, theo KH
```

### Bước 2 — Biểu đồ đề xuất & Sample Data

#### 2.1 Loại biểu đồ

```
Loại biểu đồ đề xuất : KPI Card (% tổng) + Line Chart theo tháng + Target line (80%)
Lý do chọn           : Tỷ lệ là chỉ số COMPARISON theo thời gian → Line Chart phù hợp
                       để thể hiện xu hướng. Target line rõ ràng giúp BOD thấy ngay
                       kỳ nào không đạt. KPI Card lớn ở đầu trang cho phép đọc nhanh.
                       → Bullet Chart cũng phù hợp để so sánh vs target.
Trục X               : thang_nam (theo tháng request_delivery_date)
Trục Y               : ty_le_dap_ung (%)
Tham chiếu           : Target line = 80% (hoặc target do BOD đặt)
Màu                  : Line xanh lá nếu ≥ target, đỏ nếu < target
```

#### 2.2 Sample Data

| thang_nam | qty_so_yeu_cau | qty_dap_ung_dung_han | ty_le_dap_ung | target |
|-----------|----------------|----------------------|---------------|--------|
| 10/2025   | 9500           | 8075                 | 85.0%         | 80%    |
| 11/2025   | 10200          | 8976                 | 88.0%         | 80%    |
| 12/2025   | 9800           | 6860                 | 70.0%         | 80%    |
| 01/2026   | 11000          | 9130                 | 83.0%         | 80%    |
| 02/2026   | 10500           | 7350                 | 70.0%         | 80%    |
| 03/2026   | 12000          | 9840                 | 82.0%         | 80%    |

> **Power BI Setup**: Axis = `thang_nam`, Line Values = `ty_le_dap_ung`, Constant Line = `target` (80%), Tooltips = `qty_so_yeu_cau` + `qty_dap_ung_dung_han`

### Bước 3 — Công thức tính

#### 3.1 Công thức cơ sở (grain: 1 dòng = 1 SO line)
```
ty_le_dap_ung = qty_dap_ung_dung_han / qty_so_yeu_cau

Trong đó:
  qty_so_yeu_cau      = SUM(qty_adj) từ tblFollowCustomerOrder
                        (tổng sản lượng KD yêu cầu trong kỳ)
  qty_dap_ung_dung_han = SUM(actual_qty_adj) từ OrderDetail
                         WHERE packing_date <= request_delivery_date
                         (sản lượng đã packing đúng hoặc trước hạn KH)
```

#### 3.2 Tổng hợp
```
- Tổng thể (KPI)   : SUM(qty_dap_ung) / SUM(qty_so_yeu_cau) cho kỳ báo cáo
- Theo tháng       : GROUP BY TO_CHAR(request_delivery_date, 'MM/YYYY')
- Theo KH          : GROUP BY customer_code
- Theo loại hàng   : GROUP BY loai_hang
```

#### 3.3 Business rules
```
- Ngày tính đáp ứng: packing_date ≤ request_delivery_date (dùng packing_date,
  không phải invoice_date, vì đây là thời điểm sản phẩm sẵn sàng giao)
- Loại trừ SO đã cancel (cancel_date IS NOT NULL)
- SO "Chưa Plan" (so_progress = 'Chưa Plan'): tùy chính sách — có tính vào
  mẫu số không? → ⚠️ Cần xác nhận với user
- request_delivery_date NULL: loại trừ khỏi tính toán
```

### Bước 4 — Nguồn dữ liệu

#### 4.1 Bảng nguồn
| Tên bảng nguồn | Cột cần dùng | Vai trò |
|---|---|---|
| `tblFollowCustomerOrder` | `CustomerOrderID`, `CustomerOrderLine`, `RequestDeliveryDate`, `Qty`, `CancelDate`, `Planned` | Mẫu số: sản lượng KD yêu cầu và ngày hạn giao |
| `OrderDetail` | `CustomerOrderID`, `CustomerOrderLine`, `Qty`, `QtyCancelled` | Tử số: sản lượng SX |
| `tblPacking` (qua `BagHeader`) | `BagNumber`, `PackingDate` | Ngày packing để so sánh với RequestDeliveryDate |

#### 4.2 Đánh giá khả thi
```
✅ Đủ dữ liệu : Đã có logic join SO ↔ PO ↔ Packing trong khsx_stg_orderdetail
                (join tblFollowCustomerOrder qua customer_order_id + customer_order_line,
                 join tblPacking qua bag_number).
⚠️ Câu hỏi mở: SO "Chưa Plan" (chưa có PO) có tính vào mẫu số không?
                Nếu có → ty_le_dap_ung sẽ thấp hơn thực tế.
```

> ❓ **Cần xác nhận**: SO chưa có PO (so_progress = 'Chưa Plan') có tính vào mẫu số tỷ lệ đáp ứng không?

### Bước 5 — Data Model / Logic Transform

#### 5.1 Staging layer (đã có)
```sql
-- khsx_stg_followcustomerorder: có request_delivery_date, qty_adj, cancel_date, so_progress
-- khsx_stg_orderdetail: đã join packing_date từ tblPacking
```

#### 5.2 Mart layer (đề xuất)
```sql
-- Tên model đề xuất: khsx_fct_dap_ung_kd (mới hoặc mở rộng từ khsx_fct_bag_summary)
-- Grain: 1 dòng = 1 SO line
-- Logic chính:
SELECT
    so.customer_order_id,
    so.customer_order_line,
    so.request_delivery_date,
    so.customer_code,
    so.qty_adj AS qty_so,
    SUM(CASE WHEN od.packing_date <= so.request_delivery_date
             THEN od.actual_qty_adj ELSE 0 END) AS qty_dap_ung,
    SUM(od.actual_qty_adj) AS qty_sx_total
FROM khsx_stg_followcustomerorder so
LEFT JOIN khsx_stg_orderdetail od
    ON so.customer_order_id = od.customer_order_id
    AND so.customer_order_line = od.customer_order_line
GROUP BY 1,2,3,4,5
-- Grain: 1 dòng = 1 SO line
```

#### 5.3 Tác động model
```
- Model cần tạo mới  : khsx_fct_dap_ung_kd (hoặc mở rộng khsx_fct_bag_summary)
- Model hiện có liên quan: khsx_fct_bag_summary đã có packing_status nhưng
  chưa join ngược lên request_delivery_date của SO
```

### Bước 6 — Đánh giá chỉ số

**Ưu điểm**
- Chỉ số KPI cốt lõi, phản ánh trực tiếp cam kết với khách hàng
- Có thể drill-down theo KH, tháng, loại hàng

**Nhược điểm / Hạn chế**
- Chỉ tính theo packing_date → có thể hàng đã đóng gói nhưng chưa giao thực tế
- SO "Chưa Plan" làm mẫu số lớn → tỷ lệ thấp không hẳn do SX trễ

**Rủi ro**
- Khách hàng tự thay đổi request_delivery_date (gia hạn) → tỷ lệ tăng giả tạo
- Không phân biệt được "trễ 1 ngày" vs "trễ 30 ngày" → cần thêm chỉ số leadtime (#6)

---

---

## CHỈ SỐ 4 — Tỷ lệ đáp ứng ĐH của từng xưởng

### Bước 1 — Câu hỏi chỉ số trả lời

```
Tên chỉ số : Tỷ lệ đáp ứng ĐH của từng xưởng
Câu hỏi   : Với các PO được phân công cho từng xưởng (line_name), bao nhiêu %
             sản lượng đã được packing đúng hoặc trước ngày giao KH
             (request_delivery_date từ SO)?
             → Xác định xưởng nào là điểm nghẽn trong dây chuyền sản xuất.
Đơn vị    : % (tỷ lệ 0–100%)
Chiều xem : Theo xưởng (line_name/wc_name_group), theo tháng
```

### Bước 2 — Biểu đồ đề xuất & Sample Data

#### 2.1 Loại biểu đồ

```
Loại biểu đồ đề xuất : Horizontal Bar Chart (sắp xếp tăng dần theo tỷ lệ)
Lý do chọn           : COMPARISON giữa nhiều nhóm (xưởng) → Horizontal Bar
                       dễ đọc tên xưởng dài hơn Vertical Bar.
                       Sắp xếp tăng dần giúp xưởng kém nhất hiện ngay đầu danh sách.
                       Màu đỏ cho xưởng dưới target, xanh cho xưởng đạt target.
Trục X               : ty_le_dap_ung (%)
Trục Y               : ten_xuong (line_name / wc_name_group)
Màu                  : Xanh lá nếu ≥ target (80%), đỏ nếu < target
```

#### 2.2 Sample Data

| ten_xuong       | qty_phan_cong | qty_dap_ung | ty_le_dap_ung |
|-----------------|---------------|-------------|---------------|
| Xưởng Nhẫn      | 3200          | 2880        | 90.0%         |
| Xưởng Dây       | 4100          | 3280        | 80.0%         |
| Xưởng Bông tai  | 2800          | 2016        | 72.0%         |
| Xưởng Lắc tay   | 3500          | 2380        | 68.0%         |
| Xưởng Mặt dây   | 1900          | 1140        | 60.0%         |

> **Power BI Setup**: Y Axis = `ten_xuong`, X Axis = `ty_le_dap_ung`, Conditional formatting màu theo ngưỡng target

### Bước 3 — Công thức tính

#### 3.1 Công thức cơ sở (grain: 1 dòng = 1 bag trong 1 xưởng)
```
ty_le_dap_ung_xuong =
    SUM(CASE WHEN packing_date <= request_delivery_date THEN actual_qty_adj ELSE 0 END)
    / SUM(actual_qty_adj)
    GROUP BY line_name (hoặc wc_name_group)
```

#### 3.2 Tổng hợp
```
- Theo xưởng   : GROUP BY line_name / wc_name_group
- Theo tháng   : GROUP BY line_name, TO_CHAR(request_delivery_date, 'MM/YYYY')
- Heatmap time : line_name × tháng (matrix trong Power BI)
```

#### 3.3 Business rules
```
- Xưởng xác định theo: line_name trong OrderDetail (xưởng SX cuối cùng chịu trách nhiệm)
- Loại trừ bag nội bộ (is_bag_noi_bo = 'Y')
- Loại trừ bag bị cancel (qty_cancelled = qty)
```

### Bước 4 — Nguồn dữ liệu

#### 4.1 Bảng nguồn
| Tên bảng nguồn | Cột cần dùng | Vai trò |
|---|---|---|
| `OrderDetail` | `BagNumber`, `CustomerOrderID`, `CustomerOrderLine`, `LineID`, `LineName`, `Qty`, `QtyCancelled` | Xưởng phụ trách và sản lượng PO |
| `tblFollowCustomerOrder` | `CustomerOrderID`, `CustomerOrderLine`, `RequestDeliveryDate` | Ngày hạn giao KH |
| `tblPacking` (qua `BagHeader`) | `BagNumber`, `PackingDate` | Ngày đóng gói thực tế |

#### 4.2 Đánh giá khả thi
```
✅ Đủ dữ liệu : line_name đã có trong khsx_stg_orderdetail (từ OrderDetail.LineName)
                packing_date đã được join trong khsx_stg_orderdetail
⚠️ Cần xác nhận: line_name là xưởng cuối cùng SX bag hay xưởng đầu tiên?
                  1 bag có thể đi qua nhiều xưởng (BagHistory) — xưởng nào là
                  "chịu trách nhiệm" cho tỷ lệ đáp ứng?
```

> ❓ **Cần xác nhận**: `line_name` trong `OrderDetail` là xưởng nào? Xưởng SX cuối hay xưởng nhận đơn? Có cần dùng `BagHistory` để lấy xưởng xử lý cuối cùng không?

### Bước 5 — Data Model / Logic Transform

#### 5.1 Staging (đã có)
```sql
-- khsx_stg_orderdetail: có line_name, packing_date, customer_order_id/line
-- khsx_stg_followcustomerorder: có request_delivery_date
```

#### 5.2 Mart (đề xuất mở rộng từ chỉ số #3)
```sql
-- Mở rộng khsx_fct_dap_ung_kd: thêm GROUP BY line_name
-- Grain: 1 dòng = 1 SO line × 1 line_name (xưởng)
-- Lưu ý: 1 SO line có thể split sang nhiều xưởng → cần PARTITION BY cẩn thận
```

#### 5.3 Tác động model
```
- Model cần tạo mới  : khsx_fct_dap_ung_xuong (mở rộng từ khsx_fct_dap_ung_kd)
  hoặc thêm chiều line_name vào model chính
```

### Bước 6 — Đánh giá chỉ số

**Ưu điểm**
- Xác định chính xác xưởng nào là điểm nghẽn → ưu tiên can thiệp
- Heatmap xưởng × tháng cho phép phân tích xu hướng

**Nhược điểm**
- 1 SO line split qua nhiều xưởng → phân bổ trách nhiệm chưa rõ (xưởng nào "gây ra" trễ?)
- line_name trong OrderDetail có thể là xưởng lúc plan, không phải xưởng thực tế cuối

**Rủi ro**
- Xưởng nhỏ (ít đơn) có variance lớn → 1-2 đơn trễ kéo tỷ lệ xuống mạnh, không đại diện

---

---

## CHỈ SỐ 5 — Tỷ lệ đáp ứng ĐH của từng tổ

### Bước 1 — Câu hỏi chỉ số trả lời

```
Tên chỉ số : Tỷ lệ đáp ứng ĐH của từng tổ
Câu hỏi   : Với các bag được phân công cho từng tổ sản xuất (worker_team),
             bao nhiêu % sản lượng đã packing đúng/trước ngày giao KH?
             → Drill-down sâu hơn từ chỉ số #4 (xưởng) xuống cấp tổ
             để xác định tổ cụ thể cần can thiệp.
Đơn vị    : % (tỷ lệ 0–100%)
Chiều xem : Theo tổ (worker_team), theo xưởng (line_name), theo tháng
```

### Bước 2 — Biểu đồ đề xuất & Sample Data

#### 2.1 Loại biểu đồ

```
Loại biểu đồ đề xuất : Horizontal Bar Chart (nhóm theo xưởng)
                       hoặc Matrix (xưởng × tổ) với màu conditional
Lý do chọn           : Tương tự chỉ số #4 nhưng thêm 1 chiều phân nhóm (xưởng).
                       Matrix/Heatmap phù hợp khi có nhiều tổ — màu sắc giúp
                       nhận diện nhanh vùng kém mà không cần đọc số.
Trục X               : ty_le_dap_ung (%)
Trục Y               : ten_to (worker_team)
Nhóm màu             : ten_xuong (line_name) — mỗi xưởng 1 màu nền nhóm
```

#### 2.2 Sample Data

| ten_xuong      | ten_to      | qty_phan_cong | qty_dap_ung | ty_le_dap_ung |
|----------------|-------------|---------------|-------------|---------------|
| Xưởng Nhẫn     | Tổ Nhẫn A   | 1600          | 1504        | 94.0%         |
| Xưởng Nhẫn     | Tổ Nhẫn B   | 1600          | 1376        | 86.0%         |
| Xưởng Lắc tay  | Tổ Lắc 1    | 1200          | 744         | 62.0%         |
| Xưởng Lắc tay  | Tổ Lắc 2    | 1300          | 1105        | 85.0%         |
| Xưởng Lắc tay  | Tổ Lắc 3    | 1000          | 531         | 53.1%         |

> **Power BI Setup**: Y Axis = `ten_to`, X Axis = `ty_le_dap_ung`, Legend = `ten_xuong`, Conditional formatting theo ngưỡng target

### Bước 3 — Công thức tính

#### 3.1 Công thức (grain: 1 dòng = 1 bag trong 1 tổ)
```
ty_le_dap_ung_to =
    SUM(CASE WHEN packing_date <= request_delivery_date THEN actual_qty_adj ELSE 0 END)
    / SUM(actual_qty_adj)
    GROUP BY worker_team, line_name
```

#### 3.2 Tổng hợp
```
- Theo tổ + xưởng : GROUP BY worker_team, line_name
- Theo tháng      : thêm GROUP BY TO_CHAR(request_delivery_date, 'MM/YYYY')
```

#### 3.3 Business rules
```
- worker_team lấy từ BagHeader (qua khsx_stg_orderdetail → stg_bagheader)
- Loại trừ bag nội bộ (is_bag_noi_bo = 'Y')
```

### Bước 4 — Nguồn dữ liệu

#### 4.1 Bảng nguồn
| Tên bảng nguồn | Cột cần dùng | Vai trò |
|---|---|---|
| `BagHeader` (qua `stg_bagheader`) | `BagNumber`, `WorkerTeam` | Tổ SX phụ trách bag |
| `OrderDetail` | `BagNumber`, `CustomerOrderID/Line`, `LineName`, `Qty`, `QtyCancelled` | PO và xưởng |
| `tblFollowCustomerOrder` | `CustomerOrderID/Line`, `RequestDeliveryDate` | Ngày hạn giao |
| `tblPacking` | `BagNumber`, `PackingDate` | Ngày đóng gói thực tế |

#### 4.2 Đánh giá khả thi
```
✅ Đủ dữ liệu : worker_team đã có trong khsx_stg_orderdetail (join qua stg_bagheader)
⚠️ Cần xác nhận: worker_team NULL rate cao không? BagHeader có phải lúc nào
                  cũng có worker_team không?
```

### Bước 5 — Data Model / Logic Transform

#### 5.2 Mart (đề xuất)
```sql
-- Mở rộng khsx_fct_dap_ung_xuong: thêm GROUP BY worker_team
-- Grain: 1 dòng = 1 bag_number × 1 SO line reference
```

#### 5.3 Tác động
```
- Dùng chung model với chỉ số #4, thêm chiều worker_team
- Power BI drill-down từ xưởng → tổ
```

### Bước 6 — Đánh giá chỉ số

**Ưu điểm**: Granular nhất trong chuỗi chỉ số đáp ứng — xác định đúng tổ cần hỗ trợ  
**Nhược điểm**: worker_team có thể bị NULL hoặc thay đổi trong vòng đời bag  
**Rủi ro**: Tổ nhỏ (<50 bag) có tỷ lệ fluctuate mạnh — cần đặt ngưỡng minimum sample size

---

---

## CHỈ SỐ 6 — Leadtime SX và giao hàng (SO → Packing)

### Bước 1 — Câu hỏi chỉ số trả lời

```
Tên chỉ số : Leadtime sản xuất và giao hàng từ lúc nhận SO đến Packing
Câu hỏi   : Tính từ ngày Kinh doanh tạo SO (customer_date) đến ngày packing
             thực tế, trung bình mất bao nhiêu ngày? Và phân phối leadtime
             (P50, P75, P90) như thế nào theo từng loại hàng / khách hàng?
             → Giúp KD cam kết thời gian giao hàng thực tế với khách hàng.
Đơn vị    : Ngày (số nguyên, weighted average)
Chiều xem : Theo loại hàng (catagory), theo khách hàng, theo tháng nhận SO
```

### Bước 2 — Biểu đồ đề xuất & Sample Data

#### 2.1 Loại biểu đồ

```
Loại biểu đồ đề xuất : Box Plot (phân phối P25/P50/P75/P90) theo loại hàng
                       + Line Chart (trend leadtime trung bình theo tháng)
Lý do chọn           : Leadtime là DISTRIBUTION — Box Plot phù hợp nhất để
                       thể hiện median, variance, outlier. Line Chart trend
                       giúp thấy leadtime đang cải thiện hay xấu đi.
                       → Tránh Bar Chart (ẩn đi distribution) và Pie Chart.
Trục X (Box Plot)    : loai_hang (catagory)
Trục Y               : leadtime_so_to_packing_days (ngày)
Trục X (Line)        : thang_nhan_so (MM/YYYY từ customer_date)
Trục Y (Line)        : avg_leadtime_days
```

#### 2.2 Sample Data

| order_id   | customer_code | loai_hang  | customer_date | packing_date | leadtime_days |
|------------|---------------|------------|---------------|--------------|---------------|
| ORD-001    | CUST-A        | Nhẫn       | 2026-01-05    | 2026-02-10   | 36            |
| ORD-002    | CUST-B        | Lắc tay    | 2026-01-08    | 2026-03-01   | 52            |
| ORD-003    | CUST-A        | Bông tai   | 2026-01-12    | 2026-02-15   | 34            |
| ORD-004    | CUST-C        | Dây chuyền | 2026-01-15    | 2026-03-20   | 64            |
| ORD-005    | CUST-B        | Nhẫn       | 2026-01-20    | 2026-02-28   | 39            |
| ORD-006    | CUST-A        | Mặt dây    | 2026-02-01    | 2026-03-25   | 52            |

> **Power BI Setup (Box Plot)**: Category = `loai_hang`, Values = `leadtime_days`  
> **Power BI Setup (Line)**: Axis = `thang_nhan_so`, Values = `AVG(leadtime_days)`

### Bước 3 — Công thức tính

#### 3.1 Công thức cơ sở (grain: 1 dòng = 1 bag)
```
leadtime_so_packing = packing_date - customer_date  (số ngày)

Weighted Average Leadtime (cấp PO):
  wa_leadtime = SUM(leadtime × qty_adj) / SUM(qty_adj)

Các segment leadtime:
  - SO → Plan (nhận plan SX): planned_date - customer_date
  - Plan → Packing (SX thực hiện): packing_date - planned_date
  - Packing → Invoice (giao hàng): invoice_date - packing_date
```

#### 3.2 Tổng hợp
```
- Theo loại hàng : GROUP BY loai_hang → P50, P75, P90
- Theo KH        : GROUP BY customer_code → weighted avg
- Theo tháng SO  : GROUP BY TO_CHAR(customer_date, 'MM/YYYY')
```

#### 3.3 Business rules
```
- Chỉ tính bag đã packing (packing_date IS NOT NULL)
- Loại trừ bag nội bộ (is_bag_noi_bo = 'Y')
- Outlier: leadtime > 180 ngày cần xem xét loại trừ hoặc flag riêng
```

### Bước 4 — Nguồn dữ liệu

#### 4.1 Bảng nguồn
| Tên bảng nguồn | Cột cần dùng | Vai trò |
|---|---|---|
| `tblFollowCustomerOrder` | `CustomerOrderID/Line`, `CustomerDate` | Ngày KD tạo SO |
| `OrderDetail` | `BagNumber`, `CustomerOrderID/Line`, `PlannedDate` | Ngày plan SX |
| `tblPacking` | `BagNumber`, `PackingDate` | Ngày hoàn thành đóng gói |
| `tblInvoice` | `BagNumber`, `InvoiceDate` | Ngày xuất hoá đơn |

#### 4.2 Đánh giá khả thi
```
✅ Đủ dữ liệu : Model khsx_fact_leadtime_order đã có sẵn các leadtime segment
                (po_weighted_avg_plan_leadtime, po_f2l_total_leadtime, etc.)
                Tuy nhiên model hiện tại tính từ planned_date, không phải customer_date.
⚠️ Gap nhỏ   : Cần thêm đoạn "SO → Plan" = planned_date - customer_date
                customer_date lấy từ khsx_dim_sales_order join qua customer_order_id
```

### Bước 5 — Data Model / Logic Transform

#### 5.2 Mart (mở rộng model hiện có)
```sql
-- Mở rộng khsx_fact_leadtime_order: thêm join với khsx_dim_sales_order
-- để lấy customer_date, tính thêm segment: SO → Plan
--   so_to_plan_days = min_planned_date - customer_date
--   so_to_packing_days = max_packing_date - customer_date (total leadtime từ SO)
```

#### 5.3 Tác động
```
- Model cần sửa  : khsx_fact_leadtime_order — thêm join khsx_dim_sales_order,
                   thêm cột so_to_plan_days, so_to_packing_days
```

### Bước 6 — Đánh giá chỉ số

**Ưu điểm**: Cung cấp data để KD cam kết thời gian giao hàng thực tế với KH  
**Nhược điểm**: 1 SO có nhiều bag → leadtime tổng bị kéo dài bởi bag cuối cùng  
**Rủi ro**: SO nhỏ (1-2 bag) leadtime ngắn; SO lớn leadtime dài → không so sánh được trực tiếp mà không weighted

---

---

## CHỈ SỐ 7 — Số lượng invoice

### Bước 1 — Câu hỏi chỉ số trả lời

```
Tên chỉ số : Số lượng invoice
Câu hỏi   : Trong từng ngày/tháng, có bao nhiêu chứng từ invoice được xuất
             (COUNT DISTINCT bill_no)? Và tổng sản lượng (invoice_qty_adj)
             tương ứng là bao nhiêu?
             → Theo dõi hoạt động xuất hàng hành chính, cross-check với #2.
Đơn vị    : Số chứng từ (count) và số cái (qty)
Chiều xem : Theo ngày/tháng (invoice_date), theo khách hàng
```

### Bước 2 — Biểu đồ đề xuất & Sample Data

#### 2.1 Loại biểu đồ

```
Loại biểu đồ đề xuất : KPI Card (tổng tháng) + Bar Chart theo ngày trong tháng
Lý do chọn           : Bar Chart theo ngày cho thấy pattern (cuối tháng dồn invoice?)
                       giúp phát hiện bottleneck trong quy trình xuất hàng hành chính.
Trục X               : invoice_date (theo ngày hoặc tuần)
Trục Y               : count_invoice (số chứng từ) hoặc invoice_qty_adj
Màu                  : Highlight ngày cuối tháng nếu cần phân tích pattern
```

#### 2.2 Sample Data

| invoice_date | count_bill_no | invoice_qty_adj | avg_qty_per_invoice |
|--------------|---------------|-----------------|---------------------|
| 2026-03-01   | 3             | 450             | 150                 |
| 2026-03-05   | 5             | 820             | 164                 |
| 2026-03-10   | 2             | 280             | 140                 |
| 2026-03-15   | 8             | 1350            | 169                 |
| 2026-03-20   | 4             | 620             | 155                 |
| 2026-03-28   | 12            | 2100            | 175                 |

> **Power BI Setup**: Axis = `invoice_date`, Values = `count_bill_no` (Bar) + `invoice_qty_adj` (Line trục Y2)

### Bước 3 — Công thức tính

```
count_invoice   = COUNT(DISTINCT bill_no) GROUP BY invoice_date
invoice_qty_adj = SUM(invoice_qty_adj)    GROUP BY invoice_date
```

**Business rules**:
- `invoice_date IS NOT NULL`
- Loại trừ return_qty (hoặc tách riêng)

### Bước 4 — Nguồn dữ liệu

```
✅ Đủ dữ liệu : tblInvoice → khsx_stg_tblinvoice đã có bill_no, invoice_date,
                invoice_qty_adj. Không cần join bảng khác.
```

### Bước 5 — Data Model

```sql
-- Dùng trực tiếp khsx_stg_tblinvoice, aggregate trong Power BI
-- Grain: 1 dòng = 1 bag trong 1 invoice (bill_no)
```

### Bước 6 — Đánh giá

**Ưu điểm**: Đơn giản, dữ liệu sạch, cross-check được với chỉ số #2  
**Nhược điểm**: Số chứng từ không phản ánh volume (1 invoice có thể có 1 bag hoặc 1000 bag)  
**Rủi ro**: Dồn invoice cuối tháng làm số liệu không đều → cần phân tích pattern

---

---

## CHỈ SỐ 8 — Số lượng sản xuất packing

### Bước 1 — Câu hỏi chỉ số trả lời

```
Tên chỉ số : Số lượng sản xuất packing
Câu hỏi   : Trong từng ngày/tháng, bao nhiêu sản lượng (qty_adj) đã được
             đóng gói (packing_date IS NOT NULL)?
             → Đây là sản lượng "ra khỏi chuyền SX" — thể hiện năng lực
             sản xuất thực tế, trước khi xuất invoice.
Đơn vị    : Số cái (qty_adj)
Chiều xem : Theo ngày/tháng (packing_date), theo xưởng, theo loại hàng
```

### Bước 2 — Biểu đồ đề xuất & Sample Data

#### 2.1 Loại biểu đồ

```
Loại biểu đồ đề xuất : Stacked Bar Chart theo xưởng × tháng
Lý do chọn           : COMPOSITION — xem cấu thành sản lượng packing từ
                       từng xưởng. Stacked Bar cho thấy tổng và cấu thành
                       trong cùng một biểu đồ.
Trục X               : thang_nam (MM/YYYY từ packing_date)
Trục Y               : qty_packing_adj
Màu/Stack            : ten_xuong (line_name) — mỗi xưởng 1 màu
```

#### 2.2 Sample Data

| thang_nam | ten_xuong      | qty_packing_adj |
|-----------|----------------|-----------------|
| 01/2026   | Xưởng Nhẫn     | 3100            |
| 01/2026   | Xưởng Lắc tay  | 2800            |
| 01/2026   | Xưởng Bông tai | 2200            |
| 02/2026   | Xưởng Nhẫn     | 2900            |
| 02/2026   | Xưởng Lắc tay  | 2400            |
| 02/2026   | Xưởng Bông tai | 1900            |

> **Power BI Setup**: Axis = `thang_nam`, Values = `qty_packing_adj`, Legend = `ten_xuong` (Stacked Bar)

### Bước 3 — Công thức tính

```
qty_packing_adj = SUM(actual_qty_adj)
                  WHERE packing_date IS NOT NULL
                  GROUP BY packing_date, line_name
```

### Bước 4 — Nguồn dữ liệu

```
✅ Đủ dữ liệu : tblPacking → khsx_stg_tblpacking (có bag_number, packing_date)
                JOIN OrderDetail (qua bag_number) để lấy qty_adj, line_name, loai_hang
                Logic này đã có trong khsx_stg_orderdetail (packing_date đã được join sẵn)
```

### Bước 5 — Data Model

```sql
-- Dùng khsx_stg_orderdetail WHERE packing_date IS NOT NULL
-- Grain: 1 dòng = 1 bag_number đã packing
-- Aggregate: SUM(actual_qty_adj) GROUP BY packing_date, line_name, catagory
```

### Bước 6 — Đánh giá

**Ưu điểm**: Phản ánh tốc độ sản xuất thực tế, không phụ thuộc quy trình hành chính  
**Nhược điểm**: Không biết được bao nhiêu trong số này là đúng hạn KH  
**Rủi ro**: Packing_date chỉ ghi nhận ngày đóng gói lần cuối — bag bị rework không hiện rõ

---

---

## CHỈ SỐ 9 — Nguyên nhân không đáp ứng ĐH theo xưởng và tổ

### Bước 1 — Câu hỏi chỉ số trả lời

```
Tên chỉ số : Nguyên nhân không đáp ứng ĐH của từng xưởng và từng tổ
Câu hỏi   : Với các đơn hàng bị trễ (packing_date > request_delivery_date
             hoặc chưa packing), nguyên nhân chính là gì (thiếu phụ kiện /
             thiếu đá / đang WIP / chưa đúc / chưa sync)? Phân bổ theo
             từng xưởng và tổ.
             → Phân loại nguyên nhân gốc để ưu tiên giải quyết đúng chỗ.
Đơn vị    : Số cái (qty bị trễ phân theo nguyên nhân) và %
Chiều xem : Theo nguyên nhân (loai_nguyen_nhan), theo xưởng, theo tổ
```

### Bước 2 — Biểu đồ đề xuất & Sample Data

#### 2.1 Loại biểu đồ

```
Loại biểu đồ đề xuất : Stacked Bar Chart (horizontal) theo xưởng, stack = nguyên nhân
Lý do chọn           : COMPOSITION — xem cấu thành nguyên nhân trễ trong từng
                       xưởng. Horizontal Bar vì tên nguyên nhân dài.
                       Thứ tự stack: từ nguyên nhân nghiêm trọng nhất đến nhẹ nhất.
Trục X               : qty_tre (số cái bị trễ)
Trục Y               : ten_xuong
Màu/Stack            : loai_nguyen_nhan (mỗi nguyên nhân 1 màu, tối đa 5 màu)
```

#### 2.2 Sample Data

| ten_xuong      | loai_nguyen_nhan         | qty_tre |
|----------------|--------------------------|---------|
| Xưởng Lắc tay  | Thiếu Findings           | 320     |
| Xưởng Lắc tay  | Đang WIP - Trễ           | 180     |
| Xưởng Lắc tay  | Chưa Đúc - Trễ           | 150     |
| Xưởng Mặt dây  | Thiếu Stones             | 210     |
| Xưởng Mặt dây  | Chưa Sync                | 90      |
| Xưởng Bông tai | Đang WIP - Trễ           | 120     |

> **Power BI Setup**: Y Axis = `ten_xuong`, X Axis = `qty_tre`, Legend = `loai_nguyen_nhan` (Stacked Horizontal Bar)

### Bước 3 — Công thức tính

#### 3.1 Phân loại nguyên nhân
```
Nguyên nhân được xác định qua các nguồn:

1. Thiếu phụ kiện (Findings Missing)  → tblBagMissingComp: count_findings_missing > 0
2. Thiếu đá (Stones Missing)          → tblBagMissingComp: count_stones_missing > 0
3. Chưa Đúc - Trễ                     → khsx_dim_bag: casting_status IN ('Chưa Đúc - Trễ', 'Chưa Đúc - Trễ nghiêm trọng')
4. Đang WIP - Trễ (SX trễ tiến độ)    → khsx_dim_bag: packing_status IN ('Chưa Packing - Trễ', ...)
                                           AND is_in_bagheader = 'WIP'
5. Chưa Sync (thiếu nguyên liệu sync) → khsx_dim_bag: sync_status = 'Chưa Sync'

Priority: Thiếu vật tư > Chưa Đúc > SX trễ > Chưa Sync
```

#### 3.2 Tổng hợp
```
qty_tre_by_nguyen_nhan =
    SUM(actual_qty_adj) WHERE packing_date > request_delivery_date OR packing_date IS NULL
    GROUP BY line_name, worker_team, loai_nguyen_nhan
```

### Bước 4 — Nguồn dữ liệu

#### 4.1 Bảng nguồn
| Tên bảng nguồn | Cột cần dùng | Vai trò |
|---|---|---|
| `tblBagMissingComp` | `BagNumber`, `WCName` | Nguyên nhân thiếu vật tư |
| `BagHeader` (qua `stg_bagheader`) | `BagNumber`, `WorkerTeam` | Tổ phụ trách |
| `OrderDetail` (qua `khsx_dim_bag`) | `BagNumber`, `LineID`, `LineName`, packing/casting/sync status | Nguyên nhân tiến độ SX |
| `tblFollowCustomerOrder` | `RequestDeliveryDate` | Xác định đơn nào là trễ |

#### 4.2 Đánh giá khả thi
```
✅ Đủ một phần : khsx_dim_bag đã có packing_status, casting_status, sync_status
                 khsx_stg_tblBagMissingComp đã có findings/stones missing flag
⚠️ Cần join thêm: tblBagMissingComp ↔ khsx_dim_bag ↔ khsx_stg_followcustomerorder
                   để biết bag nào trễ SO nào
⚠️ Câu hỏi mở : Ngoài các nguyên nhân trên, có nguyên nhân khác không?
                 (ví dụ: lỗi kỹ thuật, thiếu nhân công, máy hỏng...)
```

> ❓ **Cần xác nhận**: Ngoài thiếu vật tư và tiến độ SX, còn nguyên nhân nào khác cần track không? Có trường remark/reason nào trong hệ thống không?

### Bước 5 — Data Model / Logic Transform

#### 5.2 Mart (đề xuất mới)
```sql
-- Tên model đề xuất: khsx_fct_nguyen_nhan_tre
-- Logic:
WITH bags_tre AS (
    -- Xác định bag nào đang trễ so với SO
    SELECT d.bag_number, d.line_name, d.worker_team, d.actual_qty_adj,
           d.packing_date, s.request_delivery_date,
           d.packing_status, d.casting_status, d.sync_status
    FROM khsx_dim_bag d
    JOIN khsx_stg_followcustomerorder s
        ON d.customer_order_id = s.customer_order_id
        AND d.customer_order_line = s.customer_order_line
    WHERE (d.packing_date > s.request_delivery_date OR d.packing_date IS NULL)
      AND d.is_bag_noi_bo = 'N'
),
add_missing_comp AS (
    SELECT t.*, m.count_findings_missing, m.count_stones_missing
    FROM bags_tre t
    LEFT JOIN khsx_stg_tblBagMissingComp m ON t.bag_number = m.bag_number
),
classify_reason AS (
    SELECT *,
    CASE
        WHEN count_findings_missing > 0 THEN 'Thiếu Findings'
        WHEN count_stones_missing > 0   THEN 'Thiếu Stones'
        WHEN casting_status LIKE 'Chưa Đúc%Trễ%' THEN 'Chưa Đúc - Trễ'
        WHEN sync_status LIKE '%Trễ%'   THEN 'SX - Trễ (Sync)'
        WHEN packing_status LIKE 'Chưa Packing%Trễ%' THEN 'SX - Trễ (Packing)'
        ELSE 'Nguyên nhân khác'
    END AS loai_nguyen_nhan
    FROM add_missing_comp
)
SELECT line_name, worker_team, loai_nguyen_nhan,
       SUM(actual_qty_adj) AS qty_tre
FROM classify_reason
GROUP BY 1, 2, 3
-- Grain: 1 dòng = 1 xưởng × 1 tổ × 1 nguyên nhân
```

#### 5.3 Tác động
```
- Model cần tạo mới : khsx_fct_nguyen_nhan_tre
- Phụ thuộc vào    : khsx_dim_bag, khsx_stg_followcustomerorder, khsx_stg_tblBagMissingComp
```

### Bước 6 — Đánh giá

**Ưu điểm**: Tìm đúng root cause → can thiệp trúng điểm (thiếu vật tư thì đi mua, SX trễ thì điều phối người)  
**Nhược điểm**: Logic phân loại nguyên nhân có thể chồng chéo (thiếu vật tư VÀ đang trễ SX)  
**Rủi ro**: Nguyên nhân trong hệ thống chỉ reflect trạng thái hiện tại — một bag có thể thay đổi trạng thái liên tục

---

---

## CHỈ SỐ 10 — Chi tiết PO và KH bị trễ ĐH

### Bước 1 — Câu hỏi chỉ số trả lời

```
Tên chỉ số : Chi tiết các PO và khách hàng bị trễ ĐH
Câu hỏi   : Danh sách cụ thể các đơn hàng (PO/SO) và khách hàng nào đang
             bị trễ so với request_delivery_date? Trễ bao nhiêu ngày?
             Sản lượng còn lại chưa giao là bao nhiêu?
             → Bảng drill-through cho phép KD liên hệ trực tiếp với KH
             và SX để xử lý ưu tiên.
Đơn vị    : Dòng chi tiết (PO level), ngày trễ, số cái còn thiếu
Chiều xem : Theo SO/PO, theo KH, theo loại hàng, theo xưởng
```

### Bước 2 — Biểu đồ đề xuất & Sample Data

#### 2.1 Loại biểu đồ

```
Loại biểu đồ đề xuất : Table / Matrix (bảng chi tiết có sort và filter)
Lý do chọn           : Đây là dữ liệu EXPLORATORY DECLARATIVE — người dùng cần
                       xem chi tiết từng dòng để hành động cụ thể. Table là
                       lựa chọn tốt nhất (Data Viz Principles: declarative vs
                       exploratory — dùng table khi cần tra cứu cụ thể).
                       Kết hợp với conditional formatting (cột ngày trễ màu đỏ
                       nếu > 7 ngày).
Cột hiển thị         : customer_code, customer_order_id, order_id, loai_hang,
                       request_delivery_date, packing_date, so_tre_ngay,
                       qty_so, qty_da_giao, qty_con_lai, trang_thai_po
```

#### 2.2 Sample Data

| customer_code | customer_order_id | order_id  | loai_hang  | request_delivery | packing_date | so_tre_ngay | qty_so | qty_da_giao | qty_con_lai | trang_thai_po      |
|---------------|-------------------|-----------|------------|------------------|--------------|-------------|--------|-------------|-------------|---------------------|
| CUST-A        | SO-2026-001       | PO-001    | Lắc tay    | 2026-03-01       | 2026-03-08   | 7           | 500    | 500         | 0           | Packing - Trễ       |
| CUST-B        | SO-2026-002       | PO-002    | Nhẫn       | 2026-03-05       | NULL         | 7           | 300    | 0           | 300         | Chưa Packing - Trễ  |
| CUST-C        | SO-2026-003       | PO-003    | Bông tai   | 2026-03-10       | NULL         | 2           | 800    | 200         | 600         | Chưa Packing - Trễ  |
| CUST-A        | SO-2026-004       | PO-004    | Dây chuyền | 2026-02-28       | NULL         | 12          | 400    | 0           | 400         | Chưa Packing - Trễ nghiêm trọng |

> **Power BI Setup**: Table Visual, Sort theo `so_tre_ngay` DESC, Conditional formatting `so_tre_ngay` (xanh < 3 ngày, vàng 3–7 ngày, đỏ > 7 ngày)

### Bước 3 — Công thức tính

```
so_tre_ngay  = CURRENT_DATE - request_delivery_date
               (chỉ tính khi request_delivery_date < CURRENT_DATE
                AND (packing_date IS NULL OR packing_date > request_delivery_date))

qty_da_giao  = SUM(actual_qty_adj) WHERE packing_date IS NOT NULL
qty_con_lai  = qty_so - qty_da_giao

trang_thai_po = po_packing_status từ khsx_fct_bag_summary
```

### Bước 4 — Nguồn dữ liệu

#### 4.1 Bảng nguồn
| Tên bảng nguồn | Cột cần dùng | Vai trò |
|---|---|---|
| `tblFollowCustomerOrder` | `CustomerOrderID/Line`, `CustomerCode`, `RequestDeliveryDate`, `Qty` | SO header và ngày hạn |
| `OrderDetail` | `OrderID`, `CustomerOrderID/Line`, `Qty`, packing_status | PO và tiến độ |
| `tblPacking` (qua bag) | `PackingDate` | Xác nhận đã giao hay chưa |
| `khsx_fct_bag_summary` | `po_packing_status`, `pct_packed` | Trạng thái tổng hợp cấp PO |

#### 4.2 Đánh giá khả thi
```
✅ Đủ dữ liệu : Có thể build từ join SO ↔ PO ↔ packing_status
                khsx_fct_bag_summary đã có packing_status và pct_packed cấp PO
                Cần join thêm request_delivery_date từ SO
```

### Bước 5 — Data Model / Logic Transform

#### 5.2 Mart (đề xuất)
```sql
-- Tên model đề xuất: khsx_fct_po_tre (hoặc extend khsx_fct_dap_ung_kd)
-- Grain: 1 dòng = 1 SO line (customer_order_id + customer_order_line)
-- Filter: chỉ lấy dòng trễ để table gọn (hoặc để Power BI filter)
SELECT
    s.customer_code, s.customer_order_id, s.customer_order_line,
    s.request_delivery_date,
    s.qty_adj AS qty_so,
    COALESCE(f.po_actual_qty_packing_adj, 0) AS qty_da_giao,
    s.qty_adj - COALESCE(f.po_actual_qty_packing_adj, 0) AS qty_con_lai,
    CURRENT_DATE - s.request_delivery_date AS so_tre_ngay,
    f.po_packing_status
FROM khsx_dim_sales_order s
LEFT JOIN khsx_fct_bag_summary f
    ON <join key: order_id lấy từ orderdetail>
WHERE s.request_delivery_date < CURRENT_DATE
  AND s.cancel_date IS NULL
```

#### 5.3 Tác động
```
- Model cần tạo mới  : khsx_fct_po_tre (hoặc view từ các mart hiện có)
- Cần join logic     : SO ↔ PO hiện chưa có trực tiếp — cần qua customer_order_id
                       + customer_order_line (đã có trong khsx_stg_orderdetail)
```

### Bước 6 — Đánh giá

**Ưu điểm**: Công cụ hành động trực tiếp cho KD và quản lý SX  
**Nhược điểm**: Không có context tại sao trễ trong bảng này (cần drill qua chỉ số #9)  
**Rủi ro**: Khách hàng gia hạn request_delivery_date → đơn "trễ" tự biến mất; cần giữ lịch sử

---

---

## Tóm tắt Data Model cần xây dựng

| Model | Loại | Phụ thuộc | Ghi chú |
|---|---|---|---|
| `khsx_dim_sales_order` | ✅ Đã có | — | Đã có, cần verify |
| `khsx_stg_orderdetail` | ✅ Đã có | — | Có packing_date, invoice_date |
| `khsx_fct_bag_summary` | ✅ Đã có | `khsx_dim_bag` | Có packing_status cấp PO |
| `khsx_fact_leadtime_order` | ✅ Đã có | — | Cần extend thêm SO→Plan |
| `khsx_fct_dap_ung_kd` | 🆕 Cần tạo | SO + OD + Packing | Core của chỉ số #3, #4, #5 |
| `khsx_fct_nguyen_nhan_tre` | 🆕 Cần tạo | `khsx_dim_bag` + MissingComp + SO | Chỉ số #9 |
| `khsx_fct_po_tre` | 🆕 Cần tạo | SO + `khsx_fct_bag_summary` | Chỉ số #10 |

---

## Câu hỏi cần xác nhận với người dùng

1. **SO "Chưa Plan"** (chưa tạo PO): có tính vào mẫu số tỷ lệ đáp ứng (#3) không?
2. **Xưởng chịu trách nhiệm** (#4, #5): `line_name` trong `OrderDetail` là xưởng nào? Hay cần lấy từ `BagHistory`?
3. **Return qty** (#2, #7): Hàng bị trả về có trừ ra khỏi sản lượng thực tế không?
4. **`status_invoice`**: Có giá trị nào đáng loại trừ không (ví dụ: invoice tạm, invoice hủy)?
5. **Nguyên nhân khác** (#9): Ngoài thiếu vật tư và tiến độ SX, còn nguyên nhân nào hệ thống chưa track?
6. **Target tỷ lệ đáp ứng**: BOD đặt mục tiêu bao nhiêu % cho chỉ số #3, #4, #5?
