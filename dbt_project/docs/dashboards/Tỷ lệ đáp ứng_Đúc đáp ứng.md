# Tỷ lệ đáp ứng - Đúc đáp ứng

![Tỷ lệ đáp ứng - Đúc đáp ứng](./Tỷ%20lệ%20đáp%20ứng_Đúc%20đáp%20ứng.png)

## 📊 Data Story - Câu chuyện dữ liệu

**Mục đích Dashboard**: Đánh giá **tỷ lệ Đúc đáp ứng ngày Casting Date kế hoạch** (đúng hạn/trễ/sớm) cho từng PO và từng Bag. Mỗi đơn hàng (PO) được phòng Kế hoạch đặt **ngày Casting Date dự kiến**; nếu ngày Casting thực tế diễn ra sau ngày dự kiến thì được xem là **trễ hạn**. Dashboard phân tích tỷ lệ đáp ứng này theo trạng thái casting của PO, trạng thái casting của Bag, đồng thời cho biết số lượng Bag đang nằm tại các WC/công đoạn Casting hiện tại và bảng chi tiết trạng thái casting.

**Ý nghĩa**:
- Định nghĩa lại “đáp ứng” theo góc nhìn thời gian: **hoàn thành Casting đúng hoặc sớm hơn ngày Casting Date kế hoạch** (đúng hạn/sớm) hay **muộn hơn kế hoạch** (trễ hạn).
- Tỷ lệ đáp ứng Casting cao nghĩa là hầu hết Bag/PO được đúc đúng ngày kế hoạch; điều này tạo lợi thế lớn cho các công đoạn sau (TSX, XSX, Packing) và khả năng giao hàng đúng hạn.
- Phân tích tỷ lệ đáp ứng theo **trạng thái casting của PO** cho biết nhóm đơn hàng nào đang an toàn, nhóm nào có rủi ro; phân tích theo **trạng thái casting của Bag** giúp nhận diện chi tiết đến từng lô sản xuất.
- Số lượng Bag tại các WC hiện tại và bảng chi tiết trạng thái casting giúp đội vận hành biết chính xác Bag nào đang ở đâu, trạng thái casting thế nào, để ưu tiên xử lý các case trễ.

**Hành động chung**:
- Nếu **tỷ lệ đáp ứng Casting Date kế hoạch** thấp (ví dụ < 90%): xem Đúc là bottleneck và ưu tiên tăng công suất (tăng ca, thêm máy, điều chỉnh kế hoạch).
- Với các **trạng thái PO/Bag có tỷ lệ đáp ứng thấp**: drill-down tìm nguyên nhân (máy móc, khuôn, nhân sự, vật tư, quy trình phê duyệt) và xây dựng kế hoạch cải thiện cụ thể.
- Dùng danh sách Bag/PO trễ từ bảng chi tiết để lập **danh sách ưu tiên hằng ngày**, đảm bảo các Bag trễ được xử lý sớm nhất có thể để hạn chế lan rộng sang các công đoạn sau.

## 📋 Bảng hướng dẫn chi tiết

| Câu hỏi | Hướng dẫn | Mục đích | Ý nghĩa | Hành động |
|--------|----------|----------|----------|----------|
| Định nghĩa “tỷ lệ đáp ứng Casting Date kế hoạch” là gì? | Dựa vào chú thích trong dashboard: mỗi PO có một ngày Casting Date kế hoạch; so sánh ngày Casting thực tế với ngày kế hoạch để xác định trạng thái đúng hạn/sớm/trễ cho từng Bag và từng PO | Giúp người dùng hiểu đúng khái niệm “đáp ứng” trong bối cảnh Đúc | Làm rõ: đáp ứng = hoàn thành Casting **trước hoặc đúng** ngày kế hoạch; không đáp ứng = Casting **sau ngày kế hoạch** | Thống nhất cách hiểu trong toàn bộ khối sản xuất, tránh hiểu nhầm giữa “Không đáp ứng” và “Chưa tới lượt sản xuất” |
| Tỷ lệ đáp ứng Casting Date kế hoạch tổng thể hiện tại là bao nhiêu? | Xem KPI chính hoặc chỉ số tỷ lệ đáp ứng Casting tổng ở phía trên | Nắm bắt nhanh phần trăm Bag/PO Đúc đã hoàn thành đúng/sớm Casting Date kế hoạch | Tỷ lệ cao cho thấy công đoạn Đúc đang bám sát kế hoạch; tỷ lệ thấp báo hiệu nguy cơ dồn việc cho các công đoạn sau | Nếu tỷ lệ < ngưỡng mục tiêu (ví dụ 90%): cần xem chi tiết theo trạng thái PO/Bag và WC để tìm nguyên nhân chính |
| Tỷ lệ đáp ứng Casting Date kế hoạch theo trạng thái Casting của PO như thế nào? | Xem visual/phân nhóm theo trạng thái Casting của PO (chưa bắt đầu, đang đúc, đã đúc đúng hạn, đã đúc trễ, v.v.) | Đánh giá mức độ đáp ứng Casting ở cấp đơn hàng, gắn với cam kết với Kinh doanh/khách hàng | Cho thấy nhóm PO nào đang an toàn, nhóm nào có nhiều Bag trễ Casting → rủi ro cao cho toàn đơn hàng | Ưu tiên xử lý các PO có tỷ lệ Bag trễ Casting cao; phối hợp với Kinh doanh để quản lý kỳ vọng khách hàng nếu cần |
| Tỷ lệ đáp ứng Casting Date kế hoạch theo trạng thái Casting của Bag như thế nào? | Xem visual/phân nhóm theo trạng thái Casting của Bag (chưa vào Casting, đang Casting, đã Casting đúng hạn, đã Casting trễ, v.v.) | Đánh giá chi tiết ở cấp Bag, giúp thấy rõ “điểm đau” trong quá trình Casting | Phân bố này cho biết có bao nhiêu Bag đã Casting trễ dù PO tổng thể có thể vẫn trông “ổn” | Lọc các nhóm Bag “đã Casting trễ” để làm danh sách ưu tiên giải quyết, tránh kéo dài thêm sang TSX/XSX |
| Số lượng Bag hiện đang nằm tại các WC/Casting hiện tại là bao nhiêu? | Xem biểu đồ/bảng thể hiện số lượng Bag tại từng WC liên quan đến Casting (chuẩn bị sáp, đổ Casting, làm sạch, v.v.) | Biết chính xác Bag đang “kẹt” ở bước nào trong flow Casting | Nếu một WC có tồn Bag rất lớn hoặc tồn lâu nhưng trạng thái chưa tiến triển, đó là dấu hiệu nghẽn tại công đoạn đó | Xem các WC tồn lớn, kết hợp với trạng thái đúng hạn/trễ để ra quyết định: tăng người/máy, điều chỉnh thứ tự ưu tiên, hoặc cải tiến quy trình |
| Bảng chi tiết trạng thái Casting của Bag được sử dụng như thế nào? | Xem bảng chi tiết (Bag-level) hiển thị các cột: PO, Bag number, ngày Casting kế hoạch, ngày Casting thực tế, trạng thái đúng hạn/trễ, WC hiện tại, số ngày trễ, v.v. | Drill-down đến từng Bag để xử lý case-by-case, đặc biệt với các Bag trễ hoặc nằm trong PO quan trọng | Bảng là nơi kết nối đầy đủ thông tin: vừa thấy trạng thái đáp ứng Casting, vừa thấy Bag đang ở đâu trong dây chuyền | Mỗi ngày/tuần, trích xuất danh sách Bag trễ hoặc Bag thuộc PO quan trọng từ bảng này, phân công người chịu trách nhiệm follow và cập nhật trạng thái sau khi xử lý |
