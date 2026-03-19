# Tiến độ sản xuất - WC group

![Tiến độ sản xuất - WC group](./Tiến%20độ%20sản%20xuất_WC%20group.png)

## 📊 Data Story - Câu chuyện dữ liệu

**Mục đích Dashboard**: Theo dõi chi tiết tiến độ và tình trạng tồn của hàng hóa theo từng **WC Group/cụm công đoạn**, cho biết sản lượng đang nằm ở khu vực nào trong quy trình (chưa vào sản xuất, TSX, đồng bộ, XSX, đóng gói), trạng thái đúng hạn/trễ hạn, số ngày tồn tại từng WC Name, và chi tiết từng đơn hàng để ưu tiên xử lý.

**Ý nghĩa**:
- Cho biết **sản lượng tồn theo khu vực lớn** (1. Chưa vào SX, 2. Xưởng TSX, 3. Đồng bộ, 4. Xưởng sản xuất, 5. Đóng gói) qua các tháng, giúp hình dung chuỗi giá trị từ Planning đến Packing đang “nặng” ở đâu theo thời gian.
- Cho biết **tỷ trọng sản lượng đúng hạn / trễ hạn tại thời điểm hiện tại**, để đánh giá mức độ rủi ro tổng thể.
- Biểu đồ cột chồng theo WC Group với legend **Đúng hạn/Trễ hạn/Sớm** cho biết, trong số sản lượng đang tồn tại từng WC Group, bao nhiêu phần là đang trễ, đúng hạn hay sớm – từ đó nhận diện những công đoạn đang giữ nhiều hàng trễ.
- Phân tích **sản lượng và số ngày tồn tại theo từng WC Name**: tỷ lệ sản lượng tồn dưới 1 ngày, từ 1–3 ngày, và trên 3 ngày giúp nhận diện các công đoạn giữ hàng quá lâu.
- Bảng chi tiết đơn hàng cho phép drill-down đến mức PO/Bag để xem trạng thái cụ thể, ngày vào/ra, khu vực tồn, giúp ra quyết định ưu tiên theo từng case.

**Hành động chung**:
- Nếu khu vực nào (ví dụ TSX hoặc XSX) có sản lượng tồn lớn liên tục qua nhiều tháng: cần xem xét lại năng lực và kế hoạch điều phối, vì đó là điểm dồn hàng dài hạn.
- Nếu tỷ trọng sản lượng **trễ hạn** cao (ở mức tổng hoặc trong một vài WC Group): kích hoạt hành động khẩn, rà soát danh sách PO/Bag trễ và phân công xử lý.
- Với các WC Name có tỷ lệ sản lượng tồn **trên 3 ngày** cao: coi đó là bottleneck vi mô, cần đào sâu nguyên nhân (máy, người, layout, chờ phê duyệt, chờ vật tư…).
- Sử dụng bảng chi tiết đơn hàng để **lập danh sách PO/Bags ưu tiên** hằng ngày/tuần (PO lớn, trễ, hoặc gần hạn) và theo dõi lại sau khi đã can thiệp.

## 📋 Bảng hướng dẫn chi tiết

| Câu hỏi | Hướng dẫn | Mục đích | Ý nghĩa | Hành động |
|--------|----------|----------|----------|----------|
| Sản lượng tồn theo khu vực lớn (Chưa vào SX, TSX, Đồng bộ, XSX, Đóng gói) đang như thế nào? | Xem biểu đồ thể hiện sản lượng tồn theo từng khu vực: 1. Chưa vào sản xuất, 2. Xưởng TSX, 3. Đồng bộ, 4. Xưởng sản xuất (XSX), 5. Đóng gói, thường có trục thời gian theo tháng | Nắm được bức tranh tổng thể: hàng đang nằm chủ yếu ở khu vực nào trong chuỗi từ trước sản xuất đến đóng gói | Nếu một khu vực liên tục giữ nhiều hàng (ví dụ “Chưa vào SX” hoặc “Đồng bộ”) thì đó là điểm dồn hàng, làm chậm các bước sau | Ưu tiên xử lý khu vực có cột cao: đẩy nhanh việc đưa hàng vào SX, đẩy nhanh khâu đồng bộ, hoặc tăng năng lực ở xưởng bị dồn |
| Tỷ trọng sản lượng Đúng hạn/Trễ hạn hiện tại là bao nhiêu? | Xem các chỉ số hoặc biểu đồ pie/donut thể hiện tỷ trọng sản lượng đúng hạn, trễ hạn (và có thể có nhóm sớm) tại thời điểm hiện tại | Đánh giá nhanh mức độ rủi ro về việc không hoàn thành đúng hạn | Tỷ trọng trễ hạn cao nghĩa là một phần lớn sản lượng đang vượt qua ngày finish kế hoạch mà chưa hoàn thành công đoạn cần thiết | Nếu tỷ trọng trễ hạn vượt ngưỡng chấp nhận (ví dụ >10–15%): cần họp nhanh, xác định nguyên nhân chính và lập kế hoạch giảm trễ trong ngắn hạn |
| Trong từng WC Group, sản lượng tồn Đúng hạn/Trễ hạn/Sớm phân bố như thế nào? | Xem biểu đồ cột chồng sản lượng theo từng WC Group với legend thể hiện 3 trạng thái: Sớm, Đúng hạn, Trễ hạn | Nhận diện các WC Group đang giữ nhiều hàng trễ nhất hoặc ngược lại đang đi trước kế hoạch | Biểu đồ cho thấy không chỉ tổng tồn mà còn cấu trúc tồn theo trạng thái (sớm/đúng hạn/trễ) tại mỗi WC Group | Tập trung xử lý các WC Group có cột “Trễ hạn” cao: ưu tiên nhân lực, máy móc cho các công đoạn đó, hoặc điều chỉnh thứ tự ưu tiên PO/Bag qua WC Group đó |
| Sản lượng và số ngày tồn tại tại từng WC Name ra sao? | Xem bảng/visual thể hiện tại mỗi WC Name: sản lượng tồn theo các nhóm ngày: <1 ngày, 1–3 ngày, >3 ngày | Xác định các công đoạn chi tiết đang giữ hàng lâu (trên 3 ngày) | Nếu phần lớn sản lượng tại một WC Name nằm ở nhóm >3 ngày, đó là dấu hiệu bottleneck hoặc quy trình có vấn đề tại công đoạn đó | Với các WC Name có tồn >3 ngày nhiều: kiểm tra chi tiết nguyên nhân (máy hỏng, thiếu nhân công, chờ phê duyệt), sau đó đưa ra hành động cụ thể (bảo dưỡng, tăng ca, luân chuyển người, cải tiến quy trình) |
| Những đơn hàng nào cần ưu tiên xử lý theo bảng chi tiết? | Sử dụng bảng chi tiết đơn hàng (PO/Bag) để lọc theo các tiêu chí: sản lượng lớn, trạng thái trễ, khu vực tồn hiện tại, số ngày tồn, ngày finish kế hoạch | Chọn ra danh sách PO/Bag “nóng” để theo dõi và xử lý trong ca/ngày/tuần | Bảng chi tiết là nơi kết nối mọi thông tin: khu vực tồn, số ngày tồn, trạng thái hạn, sản lượng… giúp ra quyết định cụ thể, không chỉ ở mức tổng quan | Xây dựng thói quen: mỗi ngày/tuần lấy danh sách top PO/Bag rủi ro cao từ bảng này, phân công rõ ràng người theo dõi, và kiểm tra lại kết quả ở phiên họp tiếp theo |
