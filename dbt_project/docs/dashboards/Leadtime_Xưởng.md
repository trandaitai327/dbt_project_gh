# Leadtime - Xưởng

![Leadtime - Xưởng](./Leadtime_Xưởng.png)

## 📊 Data Story - Câu chuyện dữ liệu

**Mục đích Dashboard**: Đào sâu thêm từ `Leadtime - Tổng`, phân rã leadtime theo **từng xưởng/giai đoạn** (Planning, TSX/Tiền sản xuất, XSX/Xưởng sản xuất, v.v.) để xem xưởng nào đang kéo dài **Leadtime Bag trung bình** và/hoặc **Leadtime F2L**, từ đó xác định bottleneck ở cấp xưởng và lập kế hoạch tăng công suất hoặc cải tiến quy trình.

**Ý nghĩa**:
- Sử dụng cùng khung khái niệm với `Leadtime - Tổng`:
  - **Leadtime Bag trung bình**: thời gian trung bình để 1 bag đi từ Planning đến Packing, nhưng **nhìn riêng cho từng xưởng/phòng ban** (bag phải đi qua xưởng đó), phục vụ góc nhìn nội bộ sản xuất.
  - **Leadtime F2L (First-to-Last)**: thời gian trung bình để 1 PO hoàn tất toàn bộ bag của mình, có thể được phân tích theo xưởng để xem xưởng nào góp phần làm kéo dài leadtime PO.
- Phân tích leadtime chi tiết từng xưởng giúp quản lý biết xưởng nào cần ưu tiên cải tiến, xưởng nào đang hoạt động tốt.
- So sánh leadtime giữa các xưởng (và xu hướng theo tháng) cho phép phát hiện bất thường sớm, ví dụ: một xưởng nào đó bỗng tăng mạnh leadtime so với các xưởng còn lại hoặc so với chính nó ở tháng trước/năm trước.

**Hành động chung**:
- Nếu xưởng nào có leadtime (Bag trung bình hoặc F2L liên quan đến xưởng đó) dài hơn hẳn mặt bằng chung: ưu tiên xem xét tăng công suất, tối ưu bố trí chuyền, hoặc cải tiến quy trình tại xưởng đó.
- Nếu chênh lệch leadtime giữa các xưởng lớn: kiểm tra quy trình vận hành, máy móc và nhân sự, đồng thời học hỏi thực hành tốt từ các xưởng có leadtime thấp và ổn định.
- Nếu leadtime của một xưởng tăng đột ngột qua các tháng: kiểm tra bảo dưỡng máy móc, tình trạng nhân sự, chất lượng vật tư, hoặc các sự cố đặc biệt khác.

## 📋 Bảng hướng dẫn chi tiết

| Câu hỏi | Hướng dẫn | Mục đích | Ý nghĩa | Hành động |
|--------|----------|----------|----------|----------|
| Leadtime chi tiết từng xưởng/phòng ban là bao lâu? | Xem các biểu đồ cột bên trái để so sánh leadtime (Bag trung bình và/hoặc F2L liên quan) của từng đơn vị: Planning, TSX, XSX, v.v. | Nắm bắt leadtime chi tiết từng xưởng để xác định xưởng nào là bottleneck | Biểu đồ cột cho thấy từng xưởng tốn bao nhiêu ngày xử lý trên mỗi bag/PO, rất dễ so sánh giữa các xưởng | Xưởng nào có leadtime dài nhất: ưu tiên cải tiến; xưởng nào có leadtime thấp và ổn định: học hỏi và nhân bản thực hành tốt |
| Leadtime theo từng xưởng thay đổi như thế nào theo thời gian? | Xem các biểu đồ dòng để theo dõi xu hướng leadtime của từng xưởng qua các tháng, so sánh với tháng trước và cùng kỳ năm trước | Theo dõi xu hướng leadtime từng xưởng để phát hiện bất thường và đánh giá hiệu quả cải tiến | Nếu xu hướng tăng: xưởng đó đang có nguy cơ trở thành bottleneck; nếu giảm và ổn định: xưởng đang cải thiện tốt | Nếu xu hướng xấu: kiểm tra nguyên nhân (bảo dưỡng, thay đổi ca kíp, thiếu người, thay đổi quy trình) và xử lý kịp thời |
| Top khách hàng có leadtime cao nhất là những ai? | Xem visual/bảng xếp hạng \"Top khách hàng theo leadtime\" (thường nằm ở khu vực bên phải hoặc dưới cùng dashboard) để xem danh sách khách hàng được sắp xếp theo leadtime giảm dần | Xác định nhóm khách hàng đang chịu ảnh hưởng nhiều nhất bởi leadtime cao | Khách hàng có leadtime cao liên tục là nhóm có nguy cơ không hài lòng, dễ ảnh hưởng đến hình ảnh và doanh thu dài hạn | Với các khách hàng top leadtime cao: phân tích nguyên nhân theo xưởng/giai đoạn, trao đổi với Kinh doanh về kỳ vọng leadtime và ưu tiên nguồn lực để cải thiện |
| Top đơn hàng (Order/PO) đang có leadtime cao nhất là những đơn nào? | Xem bảng/visual \"Top Order theo leadtime\" để xem các PO có leadtime cao nhất, có thể kèm theo thông tin xưởng/phân xưởng liên quan | Theo dõi các đơn hàng \"đặc biệt chậm\" để có hành động xử lý case-by-case | Một số PO có leadtime rất cao sẽ kéo trung bình của cả khách hàng/xưởng lên, và thường là các case nhạy cảm cần được theo sát | Lọc các PO top leadtime cao, drill-down xem bag, xưởng và giai đoạn gây chậm, sau đó phân công rõ người chịu trách nhiệm xử lý và cập nhật tình trạng |
| Những Order nào có rủi ro tiềm ẩn dù nhìn bề ngoài có vẻ ổn? | Xem biểu đồ scatter \"Kim tứ đồ leadtime PO\" nơi trục X là `leadtime_p50` (leadtime trung bình tại phân vị 50 của từng PO), trục Y là độ chênh lệch giữa `leadtime_p90` và `leadtime_p50` | Phát hiện các PO mà leadtime trung bình (p50) đang thấp/ổn, nhưng độ phân tán lớn (p90 rất cao), tiềm ẩn rủi ro F2L tăng vọt | Những điểm nằm ở vùng **X thấp (p50 nhỏ) nhưng Y cao (chênh lệch p90 - p50 lớn)** thể hiện PO mà đa số bag đi nhanh nhưng có một số bag rất trễ, có thể làm Leadtime F2L tăng mạnh nếu không xử lý | Lọc các điểm ở vùng X thấp - Y cao, drill-down đến danh sách bag và xưởng liên quan, ưu tiên xử lý các bag chậm này (điều phối nguồn lực, đẩy nhanh công đoạn, hoặc thương lượng lại với khách) để tránh F2L của PO tăng bất ngờ |