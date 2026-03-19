# Tỷ lệ đáp ứng - XSX đáp ứng

![Tỷ lệ đáp ứng - XSX đáp ứng](./Tỷ%20lệ%20đáp%20ứng_XSX%20đáp%20ứng.png)

## 📊 Data Story - Câu chuyện dữ liệu

**Mục đích Dashboard**: Đánh giá **tỷ lệ XSX đáp ứng ngày hoàn thành sản xuất (FinishDate) kế hoạch dựa trên ngày Packing thực tế** ở công đoạn xưởng sản xuất chính. Mỗi PO/Bag có một mốc FinishDate kế hoạch; nếu ngày Packing thực tế sau FinishDate kế hoạch thì được xem là **trễ hạn**. Dashboard phân tích tỷ lệ đáp ứng này theo trạng thái Packing/FinishDate của PO, theo từng Tổ XSX, đồng thời cho biết số lượng Bag và sản lượng XSX hiện tại để dự báo khả năng giao hàng đúng hạn.

**Ý nghĩa**:
- “Đáp ứng XSX” trong ngữ cảnh dashboard này được đo bằng **ngày Packing thực tế so với FinishDate kế hoạch**: Packing trước/đúng FinishDate = đúng hạn; Packing sau FinishDate = trễ hạn.
- XSX là công đoạn nặng nhất; tỷ lệ đáp ứng XSX phản ánh trực tiếp khả năng hoàn thành kế hoạch sản xuất tổng thể.
- Phân tích chi tiết theo **Tổ trong XSX** cho phép nhận diện Tổ mạnh/yếu, nơi nào cần hỗ trợ, nơi nào có thể chia sẻ thêm việc.
- Kết hợp thông tin phần trăm đáp ứng, trạng thái XSX và sản lượng hiện tại giúp quản lý xưởng đưa ra quyết định điều phối người/máy và ưu tiên PO/Bag hợp lý.

**Hành động chung**:
- Nếu **tỷ lệ đáp ứng XSX (dựa trên Packing vs FinishDate)** < ngưỡng (ví dụ 70–85%): coi XSX là bottleneck; cần tăng công suất (tuyển thêm, tăng ca, tối ưu bố trí) hoặc điều chỉnh kế hoạch KHSX.
- Tập trung vào các Tổ có **tỷ lệ Packing đúng hạn thấp** và sản lượng lớn; tìm nguyên nhân (tay nghề, máy móc, layout, phối hợp với TSX/Đúc) và đề xuất cải tiến.
- Sử dụng bảng chi tiết để theo dõi các PO/Bag **Packing trễ FinishDate**, đặc biệt những đơn quan trọng hoặc gần hạn giao hàng, và phối hợp với Kinh doanh khi cần điều chỉnh cam kết.

## 📋 Bảng hướng dẫn chi tiết

| Câu hỏi | Hướng dẫn | Mục đích | Ý nghĩa | Hành động |
|--------|----------|----------|----------|----------|
| Tỷ lệ đáp ứng XSX tổng thể hiện tại là bao nhiêu? | Xem KPI chính hoặc chỉ số tỷ lệ đáp ứng XSX ở phía trên để biết % PO/Bag có **ngày Packing thực tế ≤ FinishDate kế hoạch** | Nắm bắt nhanh mức độ bám sát FinishDate kế hoạch của toàn bộ xưởng sản xuất | Tỷ lệ > 85% = đa số PO/Bag được Packing đúng/sớm FinishDate; 70–85% = có rủi ro; < 70% = rất nhiều PO/Bag Packing trễ | Nếu tỷ lệ dưới ngưỡng: cần ưu tiên phân tích sâu theo Tổ, PO, Bag để khoanh vùng nguyên nhân |
| Tỷ lệ đáp ứng XSX theo trạng thái Packing/FinishDate của PO như thế nào? | Xem visual phân nhóm theo trạng thái đáp ứng FinishDate của PO (chưa Packing, Packing đúng hạn, Packing trễ, v.v.) | Đánh giá mức độ đáp ứng ở cấp đơn hàng, gắn trực tiếp với khả năng giao hàng đúng hạn | Cho thấy nhóm PO nào đã được Packing đúng hạn, nhóm nào đang có Bag Packing trễ nhiều → rủi ro cao với cam kết giao hàng | Lọc các PO có trạng thái “Packing trễ” hoặc tỷ lệ Bag Packing trễ cao để đưa vào danh sách cần theo dõi sát |
| Tỷ lệ đáp ứng XSX theo từng Tổ XSX như thế nào? | Xem các biểu đồ doughnut/pie hoặc cột thể hiện tỷ lệ đáp ứng XSX theo Tổ | So sánh các Tổ để phát hiện Tổ nào hiệu suất tốt, Tổ nào cần hỗ trợ | Tổ có tỷ lệ đáp ứng thấp, đặc biệt khi gắn với sản lượng lớn, sẽ là điểm nghẽn chính của xưởng | Ưu tiên hỗ trợ (tăng người, bảo dưỡng máy, đào tạo) cho các Tổ này; học hỏi kinh nghiệm từ Tổ có tỷ lệ đáp ứng cao, ổn định |
| Sản lượng XSX hiện tại theo từng Tổ và so với target ra sao? | Xem biểu đồ cột thể hiện sản lượng thực tế vs. target XSX theo Tổ | Kết hợp góc nhìn đáp ứng (on-time) với góc nhìn sản lượng (volume) | Một Tổ có sản lượng thấp nhưng vẫn trễ có thể do tổ chức chưa tốt; Tổ có sản lượng cao nhưng vẫn đáp ứng tốt là “hình mẫu” | Dựa trên cả sản lượng và tỷ lệ đáp ứng để đánh giá công bằng, tránh chỉ nhìn một chiều |
| Bảng chi tiết trạng thái XSX (Packing vs FinishDate) của PO/Bag được sử dụng như thế nào? | Xem bảng hiển thị các cột: PO, Bag, FinishDate kế hoạch, ngày Packing thực tế, trạng thái Packing đúng hạn/trễ, Tổ, số ngày trễ, v.v. | Drill-down để xử lý các đơn quan trọng, các Bag Packing trễ hoặc gần FinishDate kế hoạch | Bảng là nơi gom toàn bộ thông tin chi tiết, giúp tránh “trượt” các case rủi ro cao dù KPI tổng vẫn đẹp | Mỗi ngày/tuần, lọc danh sách PO/Bag Packing trễ hoặc gần FinishDate, phân công rõ nhân sự xử lý và theo dõi lại kết quả |
