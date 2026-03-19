# Kế hoạch sản xuất - Mới - Đúc hoàn thành

![Kế hoạch sản xuất - Mới - Đúc hoàn thành](./Kế%20hoạch%20sản%20xuất%20-%20Mới_Đúc%20hoàn%20thành.png)

## 📊 Data Story - Câu chuyện dữ liệu

**Mục đích Dashboard**: Giám sát toàn bộ quá trình sản xuất đúc (Casting), so sánh sản lượng thực tế với kế hoạch, đánh giá năng suất thực tế từng Sáp (các tổ trong TSX - Tiền sản xuất), và phát hiện những lệch chuẩn để có hành động kịp thời.

**Ý nghĩa**:
- Dashboard cho phép quản lý giám sát tỷ lệ hoàn thành kế hoạch đúc đạt được 102%, vượt target
- Phân tích năng suất từng Sáp (từ 2.24 đến 5.01 cái/giờ) để tìm cơ hội tối ưu hóa
- Theo dõi thời gian hiệu dụng (29,196 giờ) để đánh giá hiệu số sản phẩm làm ra trong một giờ hiệu dụng

**Hành động chung**:
- Nếu tỷ lệ hoàn thành < 100%: điều chỉnh kế hoạch hoặc tăng cường nguồn lực
- Nếu Sáp nào có năng suất thấp: xem xét lý do (máy móc, nhân sự) và cải thiện
- Nếu phát hiện sản lượng thực tế < kế hoạch: khẩn cấp kiểm tra, điều chỉnh lịch sản xuất

## 📋 Bảng hướng dẫn chi tiết

| Câu hỏi | Hướng dẫn | Mục đích | Ý nghĩa | Hành động |
|--------|----------|----------|----------|----------|
| Sản lượng thực tế Đúc hiện tại là bao nhiêu? | Xem thẻ số KPI ở phía trên cùng bên trái, giá trị "Sản lượng out của Đúc" hiển thị 94,984 | Kiểm soát xem phòng Đúc có hoàn thành kế hoạch sản xuất đã đề ra | Giá trị 94,984 cái cho biết phòng Đúc đã hoàn thành sản lượng đơn hàng, có thể so sánh với KH để đánh giá tiến độ | Nếu sản lượng < KH, cần điều chỉnh tăng ca hoặc nguồn lực; Nếu sản lượng > KH, có thể giảm áp lực hoặc chuyển công suất sang công đoạn tiếp theo |
| Tổng thời gian hiệu dụng hiện tại là bao lâu? | Xem thẻ số KPI "Tổng thời gian hiệu dụng (giờ)" hiển thị 29,196 giờ | Đánh giá tổng số giờ hiệu dụng mà công nhân Đúc thực sự dành cho việc gia công tạo ra sản phẩm | Thời gian hiệu dụng được hiểu là tổng số giờ làm việc trừ đi thời gian NOP (làm việc khác không trực tiếp tạo ra sản phẩm). Ví dụ: 8 giờ làm việc, 1 giờ NOP → thời gian hiệu dụng là 7 giờ. Giá trị 29,196 giờ cho biết quy mô thời gian hiệu dụng mà phòng Đúc đã sử dụng trong kỳ | Nếu thời gian hiệu dụng lớn nhưng sản lượng thấp: cần xem lại tổ chức công việc, bố trí nhân sự, quy trình; Nếu thời gian hiệu dụng tăng cùng với sản lượng tương ứng: có thể do tăng ca/huy động thêm người, cần theo dõi chi phí kèm theo |
| Năng suất đạt được hiện tại là bao nhiêu? | Xem thẻ số KPI "Năng suất (cái/giờ)" hiển thị 3.25 cái/giờ | Theo dõi năng suất sản xuất tính theo số sản phẩm làm được trong 1 giờ hiệu dụng để so sánh với standard và phát hiện sự sụt giảm | Năng suất 3.25 cái/giờ nghĩa là trong 1 giờ hiệu dụng, trung bình công nhân Đúc làm được 3.25 sản phẩm. Chỉ số này được tính bằng cách lấy tổng sản lượng chia cho tổng thời gian hiệu dụng | Nếu năng suất < standard: kiểm tra lại máy móc, tay nghề, quy trình; Nếu năng suất tốt và ổn định: duy trì và nhân bản thực hành tốt |
| Tỷ lệ hoàn thành theo kế hoạch hiện tại là bao nhiêu? | Xem thẻ số KPI "Tỷ lệ hoàn thành" hiển thị 102% | Đánh giá mức độ hoàn thành so với kế hoạch đã lập, là chỉ số chính để đánh giá hiệu suất phòng ban | Tỷ lệ 102% cho biết phòng Đúc đã vượt target (sản lượng thực tế > KH), đây là tín hiệu tích cực | Nếu ≥ 100%: tiếp tục duy trì hiệu suất hiện tại; Nếu < 100%: cần phân tích nguyên nhân trễ tiến độ và hành động khẩn cấp |
| Tỷ lệ hoàn thành Kế hoạch TSX giữa các tổ như thế nào? | Quan sát biểu đồ cột bên trái "Tỷ lệ hoàn thành Kế hoạch TSX". Các cột xanh lá cây đại diện cho sản lượng thực tế, cột xanh đậm cho sản lượng kế hoạch, đường vàng hiển thị tỷ lệ hoàn thành (tất cả đều trên 100%) | So sánh mức độ hoàn thành Kế hoạch TSX giữa các Sáp (các tổ trong TSX) để phát hiện tổ nào chậm/nhanh, từ đó điều chỉnh lịch sản xuất | Biểu đồ cột kép + đường tỷ lệ cho phép dễ dàng nhìn thấy Sáp/tổ nào hoàn thành tốt, Sáp/tổ nào vượt mục tiêu hoặc đang chậm | Nếu Sáp/tổ nào < 100%: xem xét tăng công suất, kiểm tra máy hoặc hỗ trợ thêm; Nếu Sáp/tổ nào > 100%: có thể giảm ca hoặc chuyển nhân lực sang Sáp/tổ khác |
| Số sản phẩm làm được trong một giờ là bao nhiêu theo từng Sáp? | Xem biểu đồ cột "Số sản phẩm làm được trong một giờ" ở dưới cùng. Sáp 4 có năng suất cao nhất (5.01 cái/giờ), Sáp 3 có năng suất thấp nhất (2.24 cái/giờ) | Xác định Sáp nào có năng suất cao và thấp để lập kế hoạch cân bằng công suất | Sáp 4 vượt trội với 5.01 cái/giờ (cao nhất) trong khi Sáp 3 chỉ 2.24 cái/giờ (thấp nhất), cho thấy sự chênh lệch lớn | Nếu chênh lệch lớn: phân tích nguyên nhân (máy móc, quy trình, nhân sự) ở Sáp 3 và học hỏi từ Sáp 4; Có thể tập huấn lại nhân viên hoặc bảo dưỡng máy |
| Tỷ lệ hoàn thành Kế hoạch TSX theo thời gian tổng quát như thế nào? | Xem biểu đồ cột lớn bên phải "Tỷ lệ hoàn thành Kế hoạch TSX theo thời gian". Cột xanh lá cây (sản lượng thực tế) và cột xanh đậm (sản lượng kế hoạch) cho thấy tỷ lệ hoàn thành ở mức 102% | Đánh giá tổng thể hiệu suất Đúc so với toàn bộ kế hoạch, cung cấp cái nhìn "big picture" | Biểu đồ cột lớn ở bên phải tóm tắt tiến độ tổng thể, thể hiện 102% tỷ lệ hoàn thành của toàn phòng Đúc | Nếu tỷ lệ tổng quát ≥ 100%: dự kiến có thể hoàn thành kế hoạch tháng; Nếu < 100%: cần kiểm tra nhanh các Sáp chậm và hỗ trợ thêm |
