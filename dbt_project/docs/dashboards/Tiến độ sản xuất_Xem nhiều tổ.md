# Tiến độ sản xuất - Xem nhiều tổ

![Tiến độ sản xuất - Xem nhiều tổ](./Tiến%20độ%20sản%20xuất_Xem%20nhiều%20tổ.png)

## 📊 Data Story - Câu chuyện dữ liệu

**Mục đích Dashboard**: So sánh tiến độ sản xuất giữa nhiều Tổ cùng lúc, phát hiện Tổ nào chậm/nhanh, để điều phối nhân lực, hỗ trợ, hoặc điều chỉnh công suất.

**Ý nghĩa**:
- Dashboard cho phép quản lý so sánh hiệu suất nhiều Tổ trên cùng một màn hình
- Phát hiện nhanh Tổ nào đang chậm tiến độ để hỗ trợ kịp thời
- Dễ dàng phát hiện Tổ nào chậm để xem xét tái bố trí nhân lực từ Tổ khác

**Hành động chung**:
- Nếu Tổ nào rõ ràng chậm: hỗ trợ nhân lực từ Tổ khác hoặc tăng ca
- Nếu Tổ nào nhanh: có thể tách công việc thêm hoặc giảm áp lực
- Nếu chênh lệch Tổ lớn: kiểm tra nhân sự, máy móc, hoặc quy trình của Tổ chậm

## 📋 Bảng hướng dẫn chi tiết

| Câu hỏi | Hướng dẫn | Mục đích | Ý nghĩa | Hành động |
|--------|----------|----------|----------|----------|
| Tiến độ sản xuất của nhiều Tổ so sánh như thế nào? | Xem các biểu đồ/bảng theo từng Tổ (Tổ 1, Tổ 2, Tổ 3, v.v.) để so sánh tiến độ | So sánh tiến độ nhiều Tổ để phát hiện Tổ nào chậm | Biểu đồ side-by-side hoặc bảng cho thấy từng Tổ tiến độ như thế nào | Tổ nào chậm: ưu tiên hỗ trợ; Tổ nào nhanh: học hỏi kinh nghiệm |
| Sản lượng hiện tại của mỗi Tổ là bao nhiêu? | Xem các chỉ số hoặc biểu đồ sản lượng cho từng Tổ | Nắm bắt sản lượng thực tế từng Tổ để so sánh với target | Biểu đồ sản lượng cho thấy Tổ nào sản xuất bao nhiêu | Nếu sản lượng < target: Tổ đó chậm; Nếu > target: Tổ đó nhanh |
| Target sản lượng của mỗi Tổ là bao nhiêu? | Xem các biểu đồ so sánh hoặc chỉ số target cho từng Tổ | Biết target sản lượng từng Tổ để so sánh với hoàn thành | Chỉ số target cho biết kỳ vọng sản lượng mỗi Tổ | So sánh target với hoàn thành để đánh giá hiệu suất |
| Tổ nào đang đạt/không đạt thời gian chế tạo tiêu chuẩn? | Xem chỉ số/bảng so sánh giữa **thời gian chế tạo tiêu chuẩn** (được quy đổi từ sản lượng làm được của Tổ với năng lực sản xuất tiêu chuẩn) và **thời gian hiệu dụng thực tế** mà Tổ đó có trong 7 ngày trước | Đánh giá Tổ nào đang làm việc trong vùng an toàn về thời gian chế tạo, Tổ nào đang vượt chuẩn hoặc dưới chuẩn | Nếu thời gian tiêu chuẩn để làm hết sản lượng tương ứng nằm trong vùng 70–100% thời gian hiệu dụng mà Tổ đó thực sự có trong 7 ngày trước → Tổ đang ở vùng an toàn; nếu vượt quá 100% hoặc thấp hơn nhiều so với 70% → Tổ đang quá tải hoặc chưa khai thác hết năng lực | Tập trung hỗ trợ các Tổ có thời gian tiêu chuẩn >100% thời gian hiệu dụng (có nguy cơ trễ) và xem xét phân bổ bớt việc/đào tạo thêm cho các Tổ <70% (chưa khai thác hết năng lực) |
| Công đoạn nào đang là bottleneck cho từng Tổ? | Xem các biểu đồ chi tiết công đoạn hoặc bảng thời gian để xác định công đoạn chậm | Phát hiện công đoạn chậm của từng Tổ để hỗ trợ cụ thể | Biểu đồ chi tiết cho thấy công đoạn nào chậm | Công đoạn bottleneck: tăng nhân sự, mua máy, tối ưu quy trình |
