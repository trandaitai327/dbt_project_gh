# Kế hoạch sản xuất - Mới - Std hoàn thành

![Kế hoạch sản xuất - Mới - Std hoàn thành](./Kế%20hoạch%20sản%20xuất%20-%20Mới_Std%20hoàn%20thành.png)

## 📊 Data Story - Câu chuyện dữ liệu

**Mục đích Dashboard**: Theo dõi chi tiết tiến độ sản xuất Polishing (độ bóng/finishing) - công đoạn quan trọng định hình chất lượng sản phẩm cuối cùng trong quy trình sản xuất trang sức, so sánh hiệu suất từng Tổ để tối ưu hóa năng lực.

**Ý nghĩa**:
- Dashboard phản ánh sản lượng Polishing (170,135 cái) từ nhiều Tổ làm việc, với thời gian chế tạo tổng cộng 3,632,487 giờ
- Cho phép phân tích chi tiết từng Tổ và từng công đoạn (Filling, Assembling, Polishing, Setting, Diamond cut, Assembling Clasp)
- Phát hiện Tổ có năng suất cao nhất để nhân bản thực hành tốt

**Hành động chung**:
- Nếu Tổ nào < 100% hoàn thành: kiểm tra nguyên nhân (máy, nhân sự, quy trình) và hỗ trợ
- Nếu thời gian chế tạo quá dài: phân tích bottleneck ở công đoạn nào và cải thiện
- Nếu chênh lệch Tổ lớn: tập huấn, chuẩn hóa quy trình, hoặc tái bố trí nhân lực

## 📋 Bảng hướng dẫn chi tiết

| Câu hỏi | Hướng dẫn | Mục đích | Ý nghĩa | Hành động |
|--------|----------|----------|----------|----------|
| Sản lượng out của Polishing hiện tại là bao nhiêu? | Xem thẻ số KPI ở phía trên cùng bên trái "Sản lượng out của Polishing" hiển thị 170135 | Kiểm soát xem phòng Polishing đã hoàn thành bao nhiêu sản phẩm trong kỳ | Sản lượng 170,135 cái cho biết công suất sản xuất Polishing, so sánh với target để đánh giá tiến độ | Nếu sản lượng < target: cần kiểm tra máy, nhân sự, hoặc quy trình; Nếu ≥ target: duy trì hiệu suất, có thể tăng thêm |
| Tổng thời gian chế tạo là bao lâu? | Xem thẻ số KPI "Tổng thời gian chế tạo (giờ)" hiển thị 3,632,487 giờ | Đánh giá tổng công suất sử dụng để tính chi phí nhân công, máy móc | Phản ánh kết quả sản lượng dưới sản thời gian tiêu chuẩn tương ứng để làm ra số sản lượng đó | Nếu quá cao: tìm cách tối ưu hóa quy trình, giảm thời gian per cái, hoặc dùng để  giải thích trong trường hợp sản lượng của tổ thấp nhưng thời gian tiêu chuẩn quy đổi vẫn đạt, tức là các sảm phẩm của tổ đó làm là hàng khó |
| Tỷ lệ hoàn thành Kế hoạch XSX theo thời gian cho từng Tổ là bao nhiêu? | Xem biểu đồ cột bên trái "Tỷ lệ hoàn thành Kế hoạch XSX theo thời gian". Mỗi Tổ (Tổ 4, Tổ 1, Tổ 3, etc.) có một cột cho sản lượng thực tế và sản lượng kế hoạch | So sánh hiệu suất từng Tổ để phát hiện Tổ nào chậm, nào nhanh | Các cột cặp cho thấy sản lượng thực tế vs. KH cho từng Tổ, dễ dàng nhìn thấy chênh lệch | Tổ nào < 100%: cần điều tra nguyên nhân và hỗ trợ; Tổ nào > 100%: học hỏi kinh nghiệm |
| Thời gian chế tạo theo WC là bao lâu? | Xem bảng "Thời gian chế tạo theo WC" hiển thị chi tiết thời gian cho từng quy trình (Filling, Assembling, Polishing, Setting, Diamond cut, Assembling Clasp) | Xác định công đoạn nào tốn thời gian nhiều nhất, là bottleneck của quy trình | Bảng chi tiết cho thấy từng công đoạn tốn bao lâu, giúp phát hiện nơi cần cải thiện | Nếu Filling tốn thời gian cao: tối ưu hóa Filling; Nếu Diamond cut dài: xem xét tuyển dụng hoặc mua máy |
| Tỷ lệ hoàn thành Kế hoạch XSX theo từng Tổ như thế nào? | Xem biểu đồ cột "Tỷ lệ hoàn thành Kế hoạch XSX theo thời gian" để xem chi tiết từng Tổ. Đọc đầu tiên là danh sách Tổ được lọc (Tổ 4, Tổ 7, Tổ 1, Tổ 2, Tổ 6, Tổ 8, Tổ 3, Tổ 9, Tổ 5) | Cung cấp cái nhìn chi tiết từng Tổ XSX để quản lý có thể điều phối công suất | Biểu đồ cột cặp + đường tỷ lệ cho thấy Tổ nào hoàn thành tốt, Tổ nào vượt mục tiêu | Nếu Tổ nào kém: xem xét tăng nhân lực, bảo dưỡng máy, hoặc tập huấn lại |

