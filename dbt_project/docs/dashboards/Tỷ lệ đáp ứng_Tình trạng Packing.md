# Tỷ lệ đáp ứng - Tình trạng Packing

![Tỷ lệ đáp ứng - Tình trạng Packing](./Tỷ%20lệ%20đáp%20ứng_Tình%20trạng%20Packing.png)

# Tỷ lệ đáp ứng - Tình trạng Packing

## 📊 Data Story - Câu chuyện dữ liệu

**Mục đích Dashboard**: Dashboard này được thiết kế để theo dõi và quản lý **hiệu suất đóng gói (Packing)** trong mối tương quan với kế hoạch sản xuất. Nó tập trung vào việc nhận diện các đơn hàng (PO) và túi hàng (Bag) đang gặp vi phạm về tiến độ (trễ), phân tích nguyên nhân gây nghẽn tại công đoạn Packing (thiếu phụ liệu, đá, khuôn...) và giám sát tỷ lệ hoàn thành theo ngày.

**Ý nghĩa**:

* **Trạng thái Packing**: Dashboard phân loại rõ rệt các nhóm: *Packing - Trễ nghiêm trọng*, *Packing - Trễ*, *Packing - Đúng hạn* và *Chưa Packing*. Chỉ số **38.28% đơn hàng đang ở trạng thái Trễ nghiêm trọng** là một báo động đỏ về khả năng giao hàng.
* **Nguyên nhân tồn đọng (Bottlenecks)**: Biểu đồ Donut "Trạng thái của các Bag theo nhóm trạng thái packing" chỉ ra rằng **42.14%** sự chậm trễ đến từ **"Findings trễ" (Phụ liệu trễ)** và **19.43%** do **"Đúc trễ"**. Điều này cho thấy vấn đề không chỉ nằm ở khâu đóng gói mà còn do sự đứt gãy cung ứng từ các công đoạn trước.
* **Hiệu suất theo thời gian**: Bảng "Trạng thái của các Bag" theo ngày (từ 1/2/2026 đến 12/2/2026) cho thấy tỷ lệ hoàn thành đang giảm dần về cuối kỳ (từ >99% xuống còn ~91%), gây áp lực lớn cho những ngày cuối cùng của kế hoạch.

**Hành động chung**:

* **Xử lý khủng hoảng phụ liệu**: Làm việc ngay với bộ phận Kho/Mua hàng để giải quyết 42% lượng Bag đang chờ phụ liệu (Findings).
* **Ưu tiên đơn hàng**: Tập trung nguồn lực vào 98 đơn hàng (chiếm 57.83% số cái) đang thuộc nhóm "Trễ nghiêm trọng" để giảm thiểu tối đa mức độ bại lộ với khách hàng.
* **Điều tiết sản xuất**: Kiểm tra lại công đoạn Đúc (Casting) vì đây là nguyên nhân gây trễ lớn thứ hai (19.43%).
* **Kiểm soát hàng tồn tại WC**: Theo dõi các Bag có số ngày nằm tại công đoạn Packing (WC hiện tại) quá cao (có những Bag đã nằm 37-45 ngày) để giải phóng mặt bằng và dòng vốn.

---

## 📋 Bảng hướng dẫn chi tiết

| Câu hỏi | Hướng dẫn | Mục đích | Ý nghĩa | Hành động |
| --- | --- | --- | --- | --- |
| **Tỷ lệ đáp ứng Packing tổng thể hiện tại là bao nhiêu?** | Xem bảng "Trạng thái của các Bag theo nhóm trạng thái packing của PO". | Đánh giá mức độ hoàn thành kế hoạch tổng thể. | Chỉ có **41.80%** đơn hàng đúng hạn. Số lượng cái (Qty) trễ chiếm tới **57.83%**. | Cần huy động thêm nhân lực hoặc tăng ca cho bộ phận Packing để xử lý khối lượng hàng trễ cực lớn. |
| **Nguyên nhân chính dẫn đến chậm trễ Packing là gì?** | Quan sát biểu đồ Donut "Trạng thái của các Bag theo nhóm trạng thái packing". | Xác định bộ phận/yếu tố gây nghẽn mạch. | **Findings trễ (42.14%)** và **Đúc trễ (19.43%)** là hai nguyên nhân chủ chốt. | Đẩy nhanh tiến độ cấp phát phụ liệu và kiểm tra năng lực sản xuất của xưởng Đúc. |
| **Có bao nhiêu đơn hàng đang trong tình trạng nguy cấp?** | Kiểm tra dòng "Packing - Trễ nghiêm trọng" ở bảng đầu tiên. | Xác định quy mô các đơn hàng cần cứu vãn ngay lập tức. | **98 đơn hàng** tương ứng với **22,439 sản phẩm** đang trễ nghiêm trọng. | Lập danh sách ưu tiên "Fast track" cho các đơn hàng này trong quy trình đóng gói. |
| **Tình trạng tồn đọng tại khu vực Packing (WC) như thế nào?** | Xem bảng "Bảng chi tiết trạng thái packing của bag", cột "Số ngày trong WC". | Phát hiện các Bag bị "ngâm" quá lâu tại xưởng. | Nhiều Bag đã tồn tại Packing từ **28 đến 45 ngày**. | Kiểm tra thực tế tại xưởng xem các Bag này có gặp sự cố về chất lượng hoặc thiếu thông tin Invoice hay không. |
| **Tiến độ Packing theo ngày có ổn định không?** | Xem bảng "Trạng thái của các Bag" (góc dưới bên phải) theo cột FinishDate. | Theo dõi xu hướng đáp ứng theo thời gian thực. | Tỷ lệ đóng gói xong (Đã Packing) giảm mạnh vào ngày 12/2/2026 (chỉ đạt 91.20%). | Dự báo rủi ro tồn kho cuối kỳ tăng cao; cần rà soát lại kế hoạch nhân sự cho những ngày cuối đợt. |
| **Phụ liệu thiếu hụt (Findings) ảnh hưởng cụ thể như thế nào?** | Xem bảng chi tiết ở giữa dashboard, các cột "Qty findings missing" và "Qty findings return". | Định lượng thiệt hại do thiếu phụ liệu. | Tổng cộng có **2,655 sản phẩm** đang thiếu phụ liệu (Findings missing). | Yêu cầu bộ phận cung ứng phản hồi chính xác thời gian về hàng của các loại phụ liệu còn thiếu. |