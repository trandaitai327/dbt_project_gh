# Tỷ lệ đáp ứng - TSX đáp ứng

![Tỷ lệ đáp ứng - TSX đáp ứng](./Tỷ%20lệ%20đáp%20ứng_TSX%20đáp%20ứng.png)

## 📊 Data Story - Câu chuyện dữ liệu

**Mục đích Dashboard**: Đánh giá **tỷ lệ TSX đáp ứng ngày Sync/TSX Date kế hoạch** (đúng hạn/trễ/sớm) cho từng PO và từng Bag trong khu vực Tiền sản xuất (TSX). Mỗi đơn hàng được gán một mốc ngày dự kiến phải hoàn tất các bước TSX (sync finding, chuẩn bị sáp, v.v.); nếu ngày hoàn thành thực tế sau ngày kế hoạch thì được xem là **trễ hạn**. Dashboard phân tích tỷ lệ đáp ứng này theo trạng thái TSX của PO, trạng thái TSX của Bag, đồng thời cho biết số lượng Bag đang nằm tại các WC TSX hiện tại và bảng chi tiết trạng thái TSX của Bag.

**Ý nghĩa**:
- “Đáp ứng TSX” được hiểu là hoàn thành các bước Tiền sản xuất **trước hoặc đúng** mốc ngày TSX kế hoạch; nếu hoàn thành **sau** mốc này là không đáp ứng (trễ hạn).
- TSX đáp ứng tốt → XSX có đủ nguyên liệu đúng lúc, Packing có sản phẩm theo kế hoạch; TSX bị trễ → kéo theo dồn việc cho XSX/Packing và làm tăng rủi ro trễ giao hàng.
- Phân tích theo **trạng thái TSX của PO** cho phép nhìn ở cấp đơn hàng (order-level), còn phân tích theo **trạng thái TSX của Bag** giúp soi chi tiết từng lô sản xuất để tìm “điểm tắc”.
- Thông tin về số lượng Bag đang ở các WC TSX và bảng chi tiết trạng thái TSX giúp đội vận hành dễ dàng lập danh sách Bag/PO cần ưu tiên xử lý trong ngày/tuần.

**Hành động chung**:
- Nếu **tỷ lệ đáp ứng TSX** thấp (ví dụ < 85%): xem TSX là khu vực rủi ro, cần tăng công suất, điều chỉnh kế hoạch hoặc tổ chức lại quy trình.
- Với các **trạng thái PO/Bag TSX có tỷ lệ đáp ứng thấp**: drill-down để tìm nguyên nhân (chờ mẫu, chờ phê duyệt, thiếu vật tư, máy móc, nhân sự...) và đưa ra action cụ thể.
- Sử dụng bảng chi tiết TSX để **ưu tiên các Bag/PO trễ hoặc gần hạn TSX**, đảm bảo nguồn vào cho XSX không bị “đói”.

## 📋 Bảng hướng dẫn chi tiết

| Câu hỏi | Hướng dẫn | Mục đích | Ý nghĩa | Hành động |
|--------|----------|----------|----------|----------|
| Tỷ lệ đáp ứng TSX tổng thể hiện tại là bao nhiêu? | Xem KPI chính hoặc chỉ số tỷ lệ đáp ứng TSX ở phía trên để xem % Bag/PO hoàn thành TSX đúng/sớm ngày kế hoạch | Nắm bắt nhanh mức độ bám sát kế hoạch của toàn khu vực TSX | Tỷ lệ cao > 90% nghĩa là TSX đang cung cấp nguyên liệu kịp thời cho XSX; tỷ lệ thấp < 85% cho thấy rủi ro thiếu nguyên liệu cho các công đoạn sau | Nếu tỷ lệ thấp: cần phân tích theo trạng thái TSX của PO/Bag và theo Sáp để tìm ra “điểm tắc” chính |
| Tỷ lệ đáp ứng TSX theo trạng thái TSX của PO như thế nào? | Xem visual phân nhóm theo trạng thái TSX của PO (chưa TSX, đang TSX, đã TSX đúng hạn, đã TSX trễ, v.v.) | Đánh giá mức độ đáp ứng ở cấp đơn hàng, phục vụ trao đổi với Kinh doanh/Planning | Cho thấy nhóm PO nào đang an toàn về TSX, nhóm nào có nhiều Bag trễ TSX → có nguy cơ kéo lùi toàn bộ PO | Lọc các PO có trạng thái “TSX trễ” hoặc tỷ lệ Bag trễ TSX cao, đưa vào danh sách ưu tiên xử lý |
| Tỷ lệ đáp ứng TSX theo trạng thái TSX của Bag như thế nào? | Xem visual phân nhóm theo trạng thái TSX của Bag (chưa vào TSX, đang TSX, đã TSX đúng hạn, đã TSX trễ, v.v.) | Đánh giá chi tiết ở cấp Bag để tìm ra các bước/cụm Sáp đang chậm | Phân bố này giúp phát hiện những nhóm Bag “trễ TSX” dù tổng thể PO có thể vẫn trông ổn | Lọc nhóm Bag “TSX trễ” để ưu tiên tài nguyên (máy, người) cho các công đoạn TSX tương ứng |
| Số lượng Bag hiện đang nằm tại các WC TSX là bao nhiêu? | Xem biểu đồ/bảng thể hiện số lượng Bag theo từng WC trong TSX (ví dụ chuẩn bị sáp, đúc mẫu, kiểm tra, v.v.) | Biết hàng TSX đang dồn tại công đoạn nào nhiều nhất | Nếu một WC trong TSX có lượng tồn cao hoặc tồn lâu, đó là dấu hiệu bottleneck trong Tiền sản xuất | Xem WC nào có tồn lớn, kết hợp với trạng thái đúng hạn/trễ để hành động: tăng nhân sự, điều chỉnh lịch, ưu tiên xử lý các Bag gần hạn |
| Bảng chi tiết trạng thái TSX của Bag được sử dụng như thế nào? | Xem bảng Bag-level hiển thị PO, Bag number, ngày TSX kế hoạch, ngày TSX thực tế, trạng thái đúng hạn/trễ, WC hiện tại, số ngày trễ, v.v. | Drill-down đến từng Bag để kiểm soát, đặc biệt trong các PO lớn hoặc khách hàng quan trọng | Bảng cho phép kết nối giữa chỉ số tổng và case cụ thể, tránh bỏ sót các Bag rủi ro cao | Hàng ngày/tuần, lọc danh sách Bag trễ hoặc gần hạn TSX để đưa vào danh sách follow, đồng thời cập nhật lại trạng thái sau khi đã can thiệp |
