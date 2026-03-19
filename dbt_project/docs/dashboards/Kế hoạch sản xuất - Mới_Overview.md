# Kế hoạch sản xuất - Mới - Overview

![Kế hoạch sản xuất - Mới - Overview](./Kế%20hoạch%20sản%20xuất%20-%20Mới_Overview.png)

## 📊 Data Story - Câu chuyện dữ liệu

**Mục đích Dashboard**: Cung cấp cái nhìn tổng quan về tình hình sản xuất tháng, từ kế hoạch SO (Sales Order - Đơn hàng bán) cho đến hoàn thành Packing/Invoice, giúp quản lý nắm bắt toàn cảnh tiến độ và các vấn đề cần xử lý ngay.

**Ý nghĩa**:
- Dashboard tích hợp dữ liệu từ SO (130,222), tỷ lệ đáp ứng KH, leadtime, và tình trạng Packing/Invoice
- Cung cấp thông tin Leadtime & Xu hướng để dự báo khả năng giao hàng đúng hạn

**Hành động chung**:
- Nếu Leadtime tăng hoặc vượt ngưỡng: cảnh báo nên xem xét tách lệnh hoặc tăng nguồn lực
- Nếu sản lượng chưa Packing nhiều: ưu tiên hoàn thành giai đoạn cuối để tránh chậm giao hàng

## 📋 Bảng hướng dẫn chi tiết

| Câu hỏi | Hướng dẫn | Mục đích | Ý nghĩa | Hành động |
|--------|----------|----------|----------|----------|
| Lũy kế SO Tháng hiện tại bao nhiêu? | Xem thẻ số KPI trên cùng bên trái "Lũy kế SO Tháng Năm 2026" hiển thị 130,222 | Nắm bắt tổng lượng đơn hàng trong tháng để lập kế hoạch sản xuất | Giá trị 130,222 cái SO cho biết khối lượng công việc trong tháng là lớn, cần có kế hoạch tương ứng | Nếu SO > kế hoạch: có thể cần tăng ca, thuê thêm nhân sự, hoặc từ chối đơn; Nếu SO < kế hoạch: tối ưu hóa chi phí, giảm áp lực sản xuất |
| Tổng quan hoạt động sản xuât - kinh doanh? | Xem bảng thông tin "Tháng, Số lượng, % hoàn thành" hiển thị chi tiết từng tháng | Theo dõi xu hướng SO theo tháng để dự báo nhu cầu và lập kế hoạch dài hạn | Bảng chi tiết SO hàng tháng cho thấy mùa cao điểm và mùa thấp điểm, từ đó có thể dự báo tài chính | Dựa vào xu hướng SO: tập huấn nhân sự trước mùa cao điểm, chuẩn bị máy móc, thiết lập lịch bảo dưỡng |
| Sản lượng Packing sau thời gian Kinh doanh nhận đơn là bao nhiêu? | Xem biểu đồ cột "Sản lượng Packing sau thời gian Kinh doanh nhận đơn" để so sánh các giá trị | Phân tích mối quan hệ giữa tháng Kinh doanh nhận đơn và các tháng thực tế đóng gói (Packing) | Trong số sản lượng mà Kinh doanh nhận được ở tháng đang quan sát (ví dụ 120,000 pcs của tháng 2), biểu đồ cho biết phần trăm/số lượng được đóng gói ở từng tháng: bao nhiêu % đóng gói ngay trong tháng 2, bao nhiêu % chuyển sang tháng 3, tháng 4, v.v. Điều này giúp hiểu độ trễ và mức độ dồn việc của công đoạn Packing so với tháng nhận đơn | Nếu tỷ lệ đóng gói dồn sang các tháng sau quá lớn: cảnh báo rủi ro trễ giao hàng, cần cân nhắc tăng công suất hoặc điều chỉnh kế hoạch; nếu phần lớn được đóng gói ngay trong tháng nhận đơn: năng lực đáp ứng tốt |
| Sản lượng Invoice sau thời gian Kinh doanh nhận đơn là bao nhiêu? | Xem biểu đồ cột "Sản lượng Invoice sau thời gian Kinh doanh nhận đơn" để so sánh các giá trị | Phân tích mối quan hệ giữa tháng Kinh doanh nhận đơn và các tháng thực tế lập hóa đơn (Invoice) | Tương tự Packing, trong số sản lượng mà Kinh doanh nhận được ở tháng đang quan sát, biểu đồ cho biết phần trăm/số lượng được lập Invoice ở từng tháng. Ví dụ: 20% được xuất hóa đơn ngay trong tháng 2, 40% ở tháng 3 và 40% còn lại ở tháng 4, từ đó thấy được timing ghi nhận doanh thu so với tháng nhận đơn | Nếu phần lớn Invoice bị dồn sang các tháng sau: cần xem lại tiến độ sản xuất/giao hàng hoặc quy trình lập hóa đơn; nếu tỷ lệ xuất hóa đơn ngay trong tháng nhận đơn cao: tốt cho dòng tiền (cashflow) và đáp ứng khách hàng |
| Hiện trạng kinh doanh hiện tại như thế nào? | Xem phần "Hiện trạng kinh doanh" ở bên phải hiển thị các thông tin chi tiết về Lũy kế SO, Năng lực sản xuất, Leadtime & Xu hướng, v.v. | Cung cấp cái nhìn tổng hợp về sức khỏe kinh doanh của công ty | Phần này tóm tắt các KPI quan trọng như năng lực sản xuất, leadtime, để quản lý nắm bắt nhanh | Dùng để báo cáo với cấp trên, xác định các vấn đề cần xử lý khẩn cấp |
| Leadtime trung bình của các bộ sản xuất là bao lâu? | Xem biểu đồ dòng "Leadtime trung bình của Bộ sản xuất các tháng" để xem xu hướng leadtime | Theo dõi xu hướng leadtime để đánh giá khả năng giao hàng đúng hạn của công ty | Nếu leadtime tăng: cảnh báo rủi ro chậm giao; Nếu leadtime ổn định: lợi thế cạnh tranh | Nếu leadtime tăng đột ngột: cần kiểm tra nguyên nhân và hành động cải thiện; Nếu xu hướng xấu: có thể cần tăng công suất |
| Sản lượng chưa Packing là bao nhiêu? | Xem biểu đồ cột "Sản lượng chưa Packing" để thấy lượng sản phẩm chưa được đóng gói | Xác định bao nhiêu sản phẩm vẫn đang trong quy trình sản xuất, chưa sẵn sàng giao | Lượng chưa Packing cao cho thấy công suất sản xuất vẫn còn, nhưng cũng cảnh báo cần hoàn thành nhanh | Nếu chưa Packing quá nhiều: ưu tiên hoàn thành sản xuất, tránh chậm giao; Nếu ít: sản xuất sắp hoàn thành |
| Sản lượng hoàn thành hiện tại như thế nào? | Xem biểu đồ cột "Sản lượng hoàn thành" để so sánh tỷ lệ hoàn thành giữa các kỳ | Đánh giá hiệu suất hoàn thành kế hoạch trong các kỳ trước để dự báo tương lai | Biểu đồ cột cho thấy xu hướng hoàn thành, giúp dự báo khả năng hoàn thành tháng này | Nếu xu hướng tăng: dự kiến tháng này sẽ tốt; Nếu xu hướng giảm: cần hành động cải thiện ngay |
