**[Dashboards] – Các chỉ số báo cáo GĐ Khối Sản xuất yêu cầu**  
_Cập nhật lần cuối: 06/03/2026 (theo bản export Confluence / Google Sheet)_

---

### Chú thích trạng thái (*)

- `x` : đã có chỉ số & dữ liệu, coi như **hoàn thành**
- `o` : **chưa hoàn thành** (thiếu dữ liệu / chưa rõ nguồn / chưa thiết kế báo cáo)
- `-` : **phiên bản cũ**, giữ lại để tham khảo

---

### Cấu trúc chung

Mỗi dòng chỉ số thường có các thông tin:

- **Chỉ số theo dõi và đo lường**  
- **Đơn vị (ĐV)**  
- **Công thức / cách tính (CÔNG THỨC)**  
- **Mục tiêu (MỤC TIÊU)**  
- **Ghi chú (GHI CHÚ)**  
- **Tên báo cáo (TÊN BÁO CÁO)**  
- **Trạng thái hoàn thành (\*)**  
- **Ghi chú thêm**

---

## I. Sản lượng đơn hàng và chỉ số đáp ứng đơn hàng

- **1. Sản lượng ĐH theo KH của KD**
  - **ĐV**: SO, Pcs  
  - **Mục tiêu**: 2.200.000  
  - **Tần suất**: Theo tháng  
  - **Trạng thái**: `x`  
  - **Gắn với báo cáo**: Tỷ lệ hoàn thành (kế hoạch sản xuất – mới)

- **2. Sản lượng ĐH đã nhận được của KD**
  - **ĐV**: SO, Pcs  
  - **Trạng thái**: `x`  
  - **Gắn với báo cáo**: Tỷ lệ hoàn thành (kế hoạch sản xuất – mới)

- **3. Tỷ lệ đáp ứng ĐH cho kinh doanh**
  - **ĐV**: %  
  - **Mục tiêu**: 90%  
  - **Trạng thái**: `x`  
  - **Gắn với báo cáo**: Tỷ lệ hoàn thành (kế hoạch sản xuất – mới)

- **4. Tỷ lệ đáp ứng ĐH của từng xưởng**
  - **ĐV**: %  
  - **Mục tiêu**: 95%  
  - **Trạng thái**: `x`

- **5. Tỷ lệ đáp ứng ĐH của từng tổ**
  - **ĐV**: %  
  - **Mục tiêu**: 95%  
  - **Trạng thái**: `x`

- **6. Leadtime sản xuất và giao hàng từ lúc nhận SO – Packing**
  - **ĐV**: ngày  
  - **Mục tiêu**: 10 ngày  
  - **Trạng thái**: `x`

- **7. Số lượng invoice**
  - **Trạng thái**: `x`

- **8. Số lượng sản xuất packing**
  - **Trạng thái**: `x`

- **9. Nguyên nhân không đáp ứng ĐH của từng xưởng và từng tổ**
  - **ĐV**: PO  
  - **Dạng hiển thị**: Biểu đồ  
  - **Trạng thái**: `x`  
  - **Ghi chú**: Cần chỉ rõ các chỉ số dùng để xác định nguyên nhân; DA sẽ trực quan hóa.

- **10. Chi tiết các PO và khách hàng bị trễ ĐH**
  - **Chỉ số phụ**: Tỷ lệ đáp ứng  
  - **Trạng thái**: `x`

---

## II. Kế hoạch sản xuất

- **1. Tỷ lệ hoàn thành KHSX**
  - **ĐV**: %  
  - **Mục tiêu**: 90%  
  - **Trạng thái**: `x`  
  - **Ghi chú**: Trùng với I.3 (bản chất là tỷ lệ hoàn thành KHSX cho đơn KD).

- **2. Tỷ lệ hoàn thành KHSX của từng xưởng**
  - **ĐV**: %  
  - **Mục tiêu**: 95%  
  - **Trạng thái**: `x`  
  - **Ghi chú**: Trùng với I.4.

- **3. Tỷ lệ hoàn thành KHSX của từng tổ**
  - **ĐV**: %  
  - **Mục tiêu**: 95%  
  - **Trạng thái**: `x`  
  - **Ghi chú**: Trùng với I.5.

- **4. Phân tích tỷ lệ và số lượng hàng không hoàn thành KHSX của xưởng**
  - **Dạng hiển thị**: Biểu đồ  
  - **Trạng thái**: `x`  
  - **Ghi chú**: Logic trùng với các chỉ số tỷ lệ hoàn thành.

- **5. Phân tích tỷ lệ và số lượng hàng không hoàn thành KHSX của tổ**
  - **Dạng hiển thị**: Biểu đồ  
  - **Trạng thái**: `x`

- **6. Phân tích tỷ lệ và số lượng hàng không hoàn thành KHSX của cá nhân**
  - **Dạng hiển thị**: Biểu đồ  
  - **Trạng thái**: `o`  
  - **Lý do**: Chưa xác định được nguồn dữ liệu; nên ưu tiên mức tổ/xưởng cho báo cáo quản trị.

- **7. Chi tiết các Bag, PO hàng bị trễ trong từng công đoạn**
  - **Gắn với báo cáo**: Tiến độ sản xuất  
  - **Trạng thái**: `x`

- **8. Số lượng packing theo tháng nhận đơn**
  - **Trạng thái**: `x`

- **9. Số lượng hàng nằm trong từng công đoạn**
  - **Gắn với báo cáo**: Tiến độ sản xuất  
  - **Trạng thái**: `x`

- **10. Thời gian đồng bộ finding và thời gian In–Out khâu Finding**
  - **Mục tiêu**: 3 ngày & 1 ngày  
  - **Chỉ số loại**: Leadtime  
  - **Trạng thái**: `o`  
  - **Đề xuất**: Thay bằng các leadtime giai đoạn Planning, TSX, XSX, Invoice nếu không có đủ dữ liệu Finding.

---

## III. Năng suất lao động

- **1. Năng suất lao động trong khối**
  - **ĐV**: %  
  - **Mục tiêu**: 85%  
  - **Trạng thái**: `x`

- **2. Năng suất lao động của từng xưởng**
  - **ĐV**: %  
  - **Mục tiêu**: 85%  
  - **Trạng thái**: `x`

- **3. Năng suất lao động của từng tổ**
  - **ĐV**: %  
  - **Mục tiêu**: 85%  
  - **Trạng thái**: `x`

- **4. Năng suất lao động của từng cá nhân**
  - **ĐV**: %  
  - **Mục tiêu**: 90%  
  - **Trạng thái**: `x`

- **5. Năng suất lao động của MC**
  - **ĐV**: %  
  - **Trạng thái**: `x`  
  - **Ghi chú**: Về logic trùng khối/xưởng, cần xác định rõ mức báo cáo.

- **6. Năng suất lao động của KCS**
  - **ĐV**: %  
  - **Trạng thái**: `x`

- **7. Năng suất Pcs/giờ của từng tổ**
  - **ĐV**: SL/giờ/người  
  - **Mục tiêu**: 1.5 pcs/giờ/người  
  - **Trạng thái**: `x`

- **8. Phân tích nguyên nhân không đạt năng suất lao động của từng tổ**
  - **Trạng thái**: `x`  
  - **Ghi chú**: Người dùng đánh giá nguyên nhân dựa trên quan sát nhiều biểu đồ; cần mô hình hóa nguyên nhân nếu đưa vào hệ thống.

---

## IV. Báo cáo về công tác nhân sự

- **1. Tổng số lượng nhân sự của khối**
  - **ĐV**: số CBCNV  
  - **Trạng thái**: `x`

- **2. Tổng số lượng nhân sự của từng bộ phận**
  - **ĐV**: số CBCNV  
  - **Trạng thái**: `x`

- **3. Tỷ lệ biến động nhân sự**
  - **ĐV**: %  
  - **Mục tiêu**: < 5%  
  - **Trạng thái**: `x`  
  - **Cần làm rõ**: Công thức tính.

- **4. Số người nghỉ**
  - **ĐV**: số CBCNV  
  - **Trạng thái**: `x`  
  - **Cần làm rõ**: Xem theo cấp độ nào (ngày/tuần/tháng).

- **5. Số người tuyển dụng mới**
  - **ĐV**: số CBCNV  
  - **Trạng thái**: `x`  
  - **Cần làm rõ**: Thời gian quan sát (ngày/tuần/tháng).

- **6. Tỷ lệ nam/nữ và theo nhóm tuổi**
  - **ĐV**: %  
  - **Trạng thái**: `x`

- **7. Trình độ học vấn**
  - **ĐV**: Level  
  - **Trạng thái**: `x`

- **8. Nhân viên theo nhóm thâm niên**
  - **ĐV**: năm  
  - **Trạng thái**: `x`

- **9. Tổng số giờ đào tạo / 1 người**
  - **ĐV**: giờ/người  
  - **Mục tiêu**: 48 giờ/năm  
  - **Trạng thái**: `o` (chưa rõ nguồn dữ liệu)

---

## V. Báo cáo tình hình chất lượng

- **1. Tỷ lệ lỗi chất lượng trong sản xuất tại nhà máy**
  - **ĐV**: %  
  - **Mục tiêu**: 5%  
  - **Trạng thái**: `x`  
  - **Cần làm rõ**: Đếm theo bag hay theo sản lượng.

- **2. Chỉ số FPY**
  - **ĐV**: %  
  - **Mục tiêu**: 95%  
  - **Trạng thái**: `x`

- **3. Tỷ lệ lỗi chất lượng từng xưởng**
  - **ĐV**: %  
  - **Mục tiêu**: 5%  
  - **Trạng thái**: `x`

- **4. Tỷ lệ lỗi chất lượng trong từng tổ của từng xưởng**
  - **ĐV**: %  
  - **Mục tiêu**: 5%  
  - **Trạng thái**: `x`

- **5. Tỷ lệ lỗi chất lượng từng cá nhân trong từng tổ**
  - **ĐV**: %  
  - **Mục tiêu**: 1%  
  - **Trạng thái**: `x`

- **6. Nguyên nhân chiếm tỷ trọng lớn gây ra lỗi**
  - **ĐV**: %  
  - **Trạng thái**: `x`

- **7. Tỷ lệ khiếu nại khách hàng**
  - **ĐV**: %  
  - **Mục tiêu**: 0%  
  - **Trạng thái**: `x`

- **8. Tỷ lệ khiếu nại lỗi do từng bộ phận**
  - **ĐV**: %  
  - **Mục tiêu**: 0%  
  - **Trạng thái**: `x`  
  - **Cần làm rõ**: Mapping lỗi → bộ phận.

- **9. Số giờ đào tạo về chất lượng cho công nhân sản xuất**
  - **ĐV**: giờ  
  - **Trạng thái**: `o` (chưa có dữ liệu)

---

## VI. Hao phí và thu hồi (vàng / vật tư)

- **1. Tổng khối lượng đưa vào xưởng, tổ, công đoạn**
- **2. Tổng khối lượng out ra xưởng, tổ, công đoạn**
- **3. Tổng khối lượng bóc tách ra của xưởng, tổ, công đoạn**
  - **ĐV chung**: Lượng (trọng lượng vàng)  
  - **Nguồn**: Trọng lượng vàng vào–ra ở các tổ  
  - **Trạng thái**: `x`

- **4. Tỷ lệ bóc tách ra của xưởng, tổ, công đoạn**
  - **ĐV**: %  
  - **Mục tiêu**: 1.6–2%  
  - **Trạng thái**: `x`

- **5. Tỷ lệ thu hồi của xưởng, tổ, công đoạn / trọng lượng bóc tách**
  - **ĐV**: %  
  - **Mục tiêu**: 100%  
  - **Trạng thái**: `x`

- **6. Tỷ lệ thu hồi tổng thể nhà máy**
  - **ĐV**: %  
  - **Mục tiêu**: 100%  
  - **Trạng thái**: `o` (chưa rõ đủ nguồn dữ liệu)

---

## VII. Báo cáo tồn kho

> Nhiều chỉ số tồn kho được đánh dấu `-` (phiên bản cũ) và cần làm rõ lại yêu cầu, nghiệp vụ, nguồn dữ liệu.

- **1. Tồn kho thành phẩm** – `-` (phiên bản cũ)
- **2. Tồn kho nguyên liệu vàng** – `-`
- **3. Tổng nguyên liệu nhà máy** – `-`
- **4. Tồn kho Finding hàng có mục đích** – `-`
- **5. Tồn kho Finding hàng chưa có mục đích** – `-` (mục tiêu < 5%)
- **6. Số lượng hàng nằm trong xưởng sản xuất** – `-`
- **7. Số lượng hàng nằm HTJ** – `-`
- **8. Tồn kho CCDC sản xuất** – `-`
- **9. Tồn kho đá (VNĐ / chủng loại)** – `-`

---

## VIII. Báo cáo tình hình MMTB (máy móc thiết bị)

- **1. Tỷ lệ Downtime**
  - **ĐV**: %  
  - **Mục tiêu**: 1%  
  - **Trạng thái**: `o` (chưa có dữ liệu/nguồn rõ ràng)

- **2. Tỷ lệ hoàn thành KH bảo trì (KHBT)**
  - **ĐV**: %  
  - **Mục tiêu**: 95%  
  - **Trạng thái**: `o`

- **3. Tồn kho spare part cho MMTB**
  - **ĐV**: VNĐ  
  - **Trạng thái**: `o`

- **4. Hiệu suất sử dụng thiết bị**
  - **ĐV**: %  
  - **Mục tiêu**: 85%  
  - **Trạng thái**: `o`

---

## IX. Chi phí sản xuất

> Nhóm này phần lớn `o` – chưa có dữ liệu, hoặc cần thiết kế thêm mô hình kế toán chi phí.

- **1. Tổng chi phí sản xuất tháng của khối / phòng ban** – `o`
- **2. Chi phí sản xuất / ĐVSP (VNĐ/1 SP)** – `o`
- **3. Chi phí xưởng SX / ĐVSP** – `o`
- **4. Chi phí xưởng TSX / ĐVSP** – `o`
- **5. Chi phí phòng MC / ĐVSP** – `o`
- **6. Chi phí phòng QLCL / ĐVSP** – `o`
- **7. Chi phí phòng KTBT / ĐVSP** – `o`
- **8. Chi phí phòng KTSX / ĐVSP** – `o`
- **9. Chi phí phòng KHSX / ĐVSP** – `o`
- **10. Chi phí CCDC / ĐVSP** – `o`
- **11. Chi phí hóa chất / ĐVSP** – `o`
- **12. Tỷ lệ chi phí sản xuất / giá bán** – `o`
- **13. Chi phí điện / ĐVSP** – `o`
- **14. Chi phí nước / ĐVSP** – `o`

---

## X. An toàn và an ninh

- **1. Tai nạn lao động nặng**
  - **ĐV**: số lần  
  - **Mục tiêu**: 0  
  - **Trạng thái**: `o` (chưa có dữ liệu)

- **2. Vi phạm về an ninh**
  - **ĐV**: số lần  
  - **Mục tiêu**: 0  
  - **Trạng thái**: `o`

---

## XI. Cải tiến

- **1. Tổng số đề tài đăng ký cải tiến**
  - **ĐV**: số đề tài  
  - **Mục tiêu**: 200  
  - **Trạng thái**: `o`

- **2. Số tiền tiết kiệm (Saving cost)**
  - **ĐV**: VNĐ  
  - **Mục tiêu**: 5 tỷ  
  - **Trạng thái**: `o`

---

### Gợi ý sử dụng trong hệ thống dữ liệu / dashboard

- **Phân nhóm bảng fact**:
  - `fact_orders` (sản lượng, đáp ứng đơn hàng, leadtime, trễ hạn)  
  - `fact_production_progress` (tiến độ theo công đoạn, bag, PO, tổ, xưởng)  
  - `fact_labor_productivity` (năng suất, giờ công, nhân sự)  
  - `fact_quality` (lỗi, FPY, khiếu nại, nguyên nhân)  
  - `fact_inventory` (tồn kho vàng, thành phẩm, finding, CCDC, đá)  
  - `fact_cost` (chi phí theo trung tâm chi phí, theo SP)  
  - `fact_machines` (downtime, kế hoạch bảo trì, hiệu suất TB)

- **Các dimension chính**: `dim_time`, `dim_factory`, `dim_workshop`, `dim_team`, `dim_employee`, `dim_product`, `dim_po`, `dim_bag`, `dim_cause`, `dim_cost_center`, `dim_machine`.

File markdown này là bản tóm lược cấu trúc nghiệp vụ để AI và dbt/pipeline có thể tham chiếu khi thiết kế mô hình dữ liệu và dashboard cho Khối Sản xuất.

