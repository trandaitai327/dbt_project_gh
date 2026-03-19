# Leadtime - Tổng

![Leadtime - Tổng](./Leadtime_Tổng.png)

## 📊 Data Story - Câu chuyện dữ liệu

**Mục đích Dashboard**: Theo dõi leadtime tổng của domain KHSX qua thời gian, tập trung vào hai chỉ số chính: **Leadtime Bag trung bình** (thời gian trung bình để 1 bag đi từ Planning đến Packing – chỉ số nội bộ sản xuất) và **Leadtime F2L (First-to-Last)** (thời gian trung bình để 1 PO đi từ bag đầu tiên vào Planning đến bag cuối cùng vào Packing – chỉ số gần với trải nghiệm khách hàng). Đồng thời phân tích từng giai đoạn (Planning, TSX/Tiền sản xuất, XSX/Xưởng sản xuất, Packing, Invoice) để xác định bottleneck và tối ưu hóa.

**Ý nghĩa**:
- Leadtime Bag trung bình (ví dụ 18.9 ngày) cho biết thời gian xử lý nội bộ bình quân để một bag đi hết vòng đời sản xuất từ Planning đến Packing – **không phải** là thời gian giao hàng trung bình cho khách hàng.
- Leadtime F2L (First-to-Last) cho biết thời gian trung bình để một PO hoàn tất toàn bộ bag của mình (từ bag đầu tiên vào Planning đến bag cuối cùng vào Packing) – gần với góc nhìn leadtime mà khách hàng cảm nhận.
- Nếu đường Leadtime Bag trung bình và đường Leadtime F2L nằm gần nhau và ổn định qua các tháng, đó là tín hiệu tốt: quy trình nhất quán, ít dao động bất thường giữa từng bag và toàn bộ PO.
- Báo cáo này tập trung thể hiện **xu hướng leadtime qua các tháng** và **sự thay đổi leadtime so với tháng trước, năm trước**, giúp đánh giá nỗ lực cải thiện hoặc phát hiện xu hướng xấu đi.

**Hành động chung**:
- Nếu Leadtime Bag trung bình hoặc Leadtime F2L tăng mạnh so với tháng trước/năm trước: cảnh báo rủi ro chậm giao, cần xem xét chia lệnh, tăng công suất hoặc cải thiện quy trình.
- Nếu khoảng cách giữa hai đường Leadtime Bag trung bình và Leadtime F2L ngày càng lớn: kiểm tra xem có PO nào kéo dài bất thường (bag cuối cùng quá trễ so với mặt bằng chung) để xử lý sớm.
- Nếu giai đoạn nào trong chuỗi Planning → TSX → XSX → Packing → Invoice có leadtime cao hơn hẳn so với các giai đoạn còn lại: tập trung cải thiện giai đoạn đó (bottleneck) để giảm leadtime tổng.

## 📋 Bảng hướng dẫn chi tiết

| Câu hỏi | Hướng dẫn | Mục đích | Ý nghĩa | Hành động |
|--------|----------|----------|----------|----------|
| Leadtime trung bình tổng quát hiện tại là bao lâu? | Xem KPI chính "18.9" ở phía trên cùng bên trái, biểu thị **Leadtime Bag trung bình** (đơn vị: ngày) – thời gian trung bình để một bag đi từ Planning đến Packing | Nắm bắt thời gian xử lý nội bộ bình quân của một bag trong quy trình sản xuất | Leadtime 18.9 ngày cho biết trung bình một bag mất khoảng 19 ngày hiệu dụng để đi hết vòng đời sản xuất từ Planning đến Packing. Đây là chỉ số nội bộ, không trực tiếp là thời gian giao hàng cho khách hàng nhưng là nền tảng để đánh giá sức khỏe quy trình | Nếu Leadtime Bag trung bình tăng lên rõ rệt so với tháng trước/năm trước: cần phân tích nguyên nhân (tắc ở TSX/XSX/Packing, thiếu người, máy móc, vật tư) và đưa ra hành động cải thiện |
| Xu hướng leadtime theo từng tháng như thế nào? | Xem biểu đồ dòng phía trên hiển thị đồng thời xu hướng Leadtime Bag trung bình và Leadtime F2L theo các tháng. Đường biểu thị những dao động và xu hướng của từng chỉ số | Theo dõi xu hướng leadtime qua các tháng và so với tháng trước, năm trước | Nếu cả hai đường đều giảm hoặc ổn định ở mức hợp lý: xu hướng tốt; nếu một trong hai tăng mạnh hoặc dao động lớn: rủi ro về khả năng giao hàng hoặc tính nhất quán quy trình | Dựa vào xu hướng để lập kế hoạch tuyển dụng, tăng/giảm ca, bảo dưỡng máy móc, hoặc thương lượng lại SLA với khách hàng nếu cần |
| So sánh leadtime giữa các giai đoạn sản xuất khác nhau là bao nhiêu? | Xem các biểu đồ cột ở giữa để so sánh leadtime giữa các giai đoạn: Planning, TSX/Tiền sản xuất, XSX/Xưởng sản xuất, Packing, Invoice | Xác định giai đoạn nào tốn thời gian nhiều nhất (bottleneck), để tập trung cải thiện | Biểu đồ cột cho thấy từng giai đoạn tốn bao lâu, dễ dàng nhìn thấy giai đoạn nào dài nhất | Tập trung cải thiện giai đoạn có leadtime dài nhất (ví dụ TSX hoặc XSX) để kéo giảm leadtime tổng và cải thiện cả Leadtime Bag trung bình lẫn Leadtime F2L |
| Leadtime thay đổi thế nào qua các kỳ báo cáo? | Xem tất cả các biểu đồ để theo dõi sự thay đổi của leadtime qua thời gian, bao gồm so sánh với tháng trước và cùng kỳ năm trước | Theo dõi sự ổn định của leadtime, phát hiện bất thường và đánh giá hiệu quả các chương trình cải tiến | Nếu leadtime ổn định hoặc giảm dần: dễ lên kế hoạch giao hàng và cho thấy cải tiến có hiệu quả; Nếu dao động lớn hoặc tăng trở lại: khó dự báo, cần tìm nguyên nhân | Nếu dao động lớn: kiểm tra các sự kiện đặc biệt (bảo dưỡng, lễ, thiếu hụt, thay đổi quy trình), đồng thời xem giai đoạn/bộ phận nào đóng góp nhiều nhất vào sự thay đổi để có action cụ thể |
