# Tiến độ sản xuất - Tiến độ

![Tiến độ sản xuất - Tiến độ](./Tiến%20độ%20sản%20xuất_Tiến%20độ.png)

## 📊 Data Story - Câu chuyện dữ liệu

**Mục đích Dashboard**: Theo dõi **trạng thái tiến độ sản xuất hiện tại của các Bag và PO**, cho biết mỗi Bag đang nằm ở công đoạn nào (WC Group), tồn tại đó bao nhiêu ngày, mức độ hoàn thành Packing của từng PO, số ngày còn lại đến ngày finish kế hoạch, và tỷ trọng đơn hàng/bag đã bị trễ; từ đó hỗ trợ ưu tiên xử lý trong ngắn hạn.

**Ý nghĩa**:
- Cho biết **Bag đang ở đâu trong quy trình**: nhóm công đoạn/WC Group nào đang giữ nhiều hàng nhất, mỗi nhóm tồn tại bao nhiêu ngày → nhìn rõ điểm nghẽn hiện tại.
- Cho biết **cấu trúc đơn hàng**: bao nhiêu PO thuộc nhóm sản lượng lớn (ví dụ >700 sản phẩm) cần đặc biệt chú ý vì tác động lớn đến tổng sản lượng.
- Phân tích **mức độ hoàn thành Packing của PO** theo các nhóm phần trăm (Bag đã Packing <25%, 25–75%, >75%) để biết có bao nhiêu PO còn rất sớm, bao nhiêu đang giữa chừng, bao nhiêu gần hoàn thành.
- Cho biết **sản lượng theo số ngày còn lại đến ngày finish kế hoạch** (nhóm >20 ngày, 6–10 ngày, 0–5 ngày, và nhóm đã trễ – đã qua ngày finish mà chưa vào Packing) để ưu tiên xử lý các PO/Bag gần đến hạn hoặc đã trễ.
- Đo **tỷ trọng PO có Bag trễ** và **tỷ trọng sản lượng Bag trễ** để lượng hóa mức độ rủi ro hiện tại.
- Phân bố **số lượng đơn hàng theo số ngày đã nằm trong sản xuất** (tính từ khi bắt đầu vào sản xuất sau Planning out đến hiện tại), giúp thấy phần lớn sản lượng hiện tại đã nằm trong xưởng bao nhiêu ngày.

**Hành động chung**:
- Tập trung trước vào các **PO có nhiều Bag thuộc nhóm “trễ” hoặc “0–5 ngày còn lại”**, đặc biệt là các PO có sản lượng lớn; phân công rõ trách nhiệm xử lý.
- Nếu **tỷ trọng PO hoặc sản lượng Bag trễ** tăng cao: xem xét điều chỉnh ưu tiên kế hoạch, tăng ca hoặc tái phân bổ nguồn lực giữa các WC Group.
- Nếu WIP tập trung quá nhiều tại một vài **WC Group**: coi đó là bottleneck hiện tại và ưu tiên tối ưu (bổ sung người, máy, hoặc đơn giản hóa quy trình).
- Sử dụng phân bố **số ngày đã nằm trong sản xuất** để rà soát các PO/Bag “nằm lâu bất thường” nhưng chưa vào Packing, tránh để chúng âm thầm kéo dài leadtime và tạo rủi ro F2L về sau.

## 📋 Bảng hướng dẫn chi tiết

| Câu hỏi | Hướng dẫn | Mục đích | Ý nghĩa | Hành động |
|--------|----------|----------|----------|----------|
| Trạng thái tiến độ sản xuất hiện tại của các Bag là gì? | Xem các visual chính hiển thị danh sách/các nhóm Bag theo công đoạn (WC Group) và số ngày tồn tại tại nhóm đó | Nắm bắt nhanh mỗi Bag đang ở đâu trong quy trình và đã nằm ở đó bao lâu | Thể hiện rõ bức tranh WIP: Bag đang trải đều hay dồn ở một vài công đoạn, và có Bag nào tồn tại lâu bất thường | Ưu tiên kiểm tra các Bag tồn nhiều ngày ở cùng một WC Group, xem có vấn đề về máy, nhân sự hay thiếu vật tư để xử lý |
| Sản lượng WIP đang nằm ở các WC Group nào là nhiều nhất? | Xem biểu đồ cột "Sản lượng tồn qua các WC Group" để thấy lượng Bag tồn tại từng nhóm công đoạn | Xác định công đoạn/WC Group đang giữ nhiều WIP nhất | Biểu đồ cho biết hàng phần lớn đang nằm ở đâu (ví dụ TSX, XSX, Packing chờ, v.v.), giúp nhận diện bottleneck theo trạng thái | Tập trung nguồn lực vào các WC Group có cột cao nhất: tăng ca, điều chuyển người/máy, hoặc điều chỉnh ưu tiên để giải phóng hàng tồn |
| Có những PO lớn nào cần đặc biệt chú ý? | Xem visual/bảng phân nhóm PO theo sản lượng (ví dụ nhóm >700 pcs, 300–700 pcs, <300 pcs) | Biết những PO có tổng sản lượng lớn để ưu tiên theo dõi tiến độ | PO có sản lượng lớn nếu bị chậm sẽ kéo theo ảnh hưởng lớn đến tỷ lệ hoàn thành KHSX và đáp ứng đơn hàng | Lọc nhóm PO lớn và kết hợp xem mức độ Packing, số ngày còn lại, trạng thái Bag để đưa vào danh sách “PO critical” cần theo sát hàng ngày |
| Tỷ trọng PO theo mức độ hoàn thành Packing như thế nào? | Xem biểu đồ/visual phân nhóm PO theo phần trăm sản lượng Bag đã Packing: <25%, từ 25–75%, và >75% | Đánh giá mức độ tiến triển của toàn bộ PO trong chuỗi từ góc nhìn Packing | Cho biết có bao nhiêu % PO còn rất sớm (Packing <25%), bao nhiêu đang giữa chừng (25–75%), và bao nhiêu gần hoàn thành (>75%) | Nếu tỷ trọng PO ở nhóm <25% quá lớn: cần đẩy nhanh các công đoạn trước Packing; nếu nhiều PO ở nhóm 25–75% nhưng không tiến triển: xem xét lại bottleneck trung gian |
| Sản lượng và số PO theo số ngày còn lại đến ngày finish kế hoạch ra sao? | Xem biểu đồ/visual phân nhóm theo số ngày còn lại đến `finishdate` kế hoạch: >20 ngày, 6–10 ngày, 0–5 ngày, và nhóm “trễ” (đã qua ngày finish mà Bag chưa vào Packing) | Ưu tiên xử lý các PO/Bag gần đến hạn hoặc đã trễ | Nhìn rõ bao nhiêu sản lượng nằm trong nhóm gần đến hạn hoặc đã trễ, từ đó đánh giá rủi ro hoàn thành kế hoạch | Tập trung đầu tiên vào nhóm “trễ” và “0–5 ngày còn lại”; phân bổ thêm nguồn lực, điều chỉnh kế hoạch hoặc chủ động trao đổi với Kinh doanh/khách hàng nếu cần |
| Tỷ trọng PO và sản lượng Bag trễ hiện tại là bao nhiêu? | Xem các chỉ số/tỷ lệ thể hiện phần trăm PO có Bag trễ và phần trăm sản lượng Bag trễ (so với tổng) | Đo lường mức độ rủi ro trễ hiện tại một cách định lượng | Tỷ trọng PO/Bags trễ cao cho thấy tình trạng chậm tiến độ đang lan rộng, không chỉ là vài case lẻ tẻ | Đặt ngưỡng cảnh báo (ví dụ >10–15%) để kích hoạt hành động khẩn: họp nhanh, rà soát danh sách PO trễ, phân công xử lý cụ thể |
| Các đơn hàng đã nằm trong sản xuất bao nhiêu ngày? | Xem biểu đồ phân bố số lượng đơn hàng theo số ngày đã nằm trong sản xuất (tính từ khi bắt đầu sản xuất sau Planning out đến hiện tại) | Hiểu phân bố “tuổi” WIP: phần lớn đơn hàng hiện tại đã nằm trong xưởng bao nhiêu ngày | Nếu đa số đơn hàng đã nằm trong sản xuất quá lâu nhưng chưa vào Packing, đó là dấu hiệu tiềm ẩn rủi ro leadtime và F2L tăng cao | Lọc các đơn hàng nằm trong sản xuất lâu nhất nhưng chưa Packing, drill-down theo WC Group/công đoạn để xử lý dứt điểm, tránh “đơn hàng già” |
