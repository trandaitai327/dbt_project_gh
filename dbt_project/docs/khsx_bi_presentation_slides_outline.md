# Outline Slide Deck - Bộ báo cáo BI Kế hoạch sản xuất (KHSX)

Tài liệu này cung cấp outline chi tiết cho từng slide để tạo slide deck trong Canvas hoặc PowerPoint.

---

## PHẦN MỞ ĐẦU (5 slides)

### Slide 1: Title Slide
**Tiêu đề**: Bộ báo cáo BI Kế hoạch sản xuất (KHSX)
**Phụ đề**: Giới thiệu và hướng dẫn sử dụng
**Thông tin**:
- Ngày trình bày: [Ngày]
- Người trình bày: Team DA
- Đối tượng: Khối sản xuất

---

### Slide 2: Agenda
**Tiêu đề**: Nội dung buổi trình bày

**Danh sách**:
1. Check-in & Ice-breaker (10 phút)
2. Bối cảnh, mục đích, ý nghĩa & phạm vi (20 phút)
3. Giới thiệu bộ báo cáo KHSX (15 phút)
4. Walkthrough 4 dashboard (90-100 phút)
5. Thống nhất cách sử dụng (15 phút)
6. Hỏi đáp & Tổng kết (20-30 phút)

**Tổng thời gian**: 2.5-3 giờ

---

### Slide 3: Bối cảnh vận hành
**Tiêu đề**: Quy trình vận hành doanh nghiệp

**Nội dung**:
- Sơ đồ: SO → PO → Sản xuất → Packing → Invoice
- Vai trò của từng bộ phận trong chuỗi

**Speaker note**: "Trước khi đi vào chi tiết, mình muốn nhắc lại bối cảnh vận hành của doanh nghiệp. Chúng ta có chuỗi vận hành từ đơn hàng bán (SO) đến đơn hàng sản xuất (PO), qua quá trình sản xuất, packing và cuối cùng là invoice."

---

### Slide 4: Vấn đề hiện tại
**Tiêu đề**: Những khó khăn hiện tại

**Nội dung** (bullet points):
- ❌ Khó trả lời nhanh về tỷ lệ đáp ứng đơn hàng
- ❌ Khó theo dõi leadtime từ SO đến Packing/Invoice
- ❌ Khó xác định nguyên nhân trễ theo từng xưởng/tổ/cá nhân
- ❌ Khó đánh giá hoàn thành kế hoạch sản xuất
- ❌ Khó theo dõi số lượng hàng đang nằm ở từng công đoạn (WIP)

**Speaker note**: "Những vấn đề này đã được Giám đốc khối sản xuất và phòng Kế hoạch xác định. Bộ báo cáo KHSX được xây dựng để giải quyết những vấn đề này."

---

### Slide 5: Câu hỏi nghiệp vụ trọng tâm
**Tiêu đề**: 20 câu hỏi nghiệp vụ cần trả lời

**Nhóm I: Sản lượng đơn hàng và chỉ số đáp ứng đơn hàng** (10 câu hỏi)
- Sản lượng ĐH theo KH của KD
- Sản lượng ĐH đã nhận được của KD
- Tỷ lệ đáp ứng ĐH cho kinh doanh
- Tỷ lệ đáp ứng ĐH của từng xưởng/tổ
- Leadtime sản xuất và giao hàng
- Số lượng invoice/packing
- Nguyên nhân không đáp ứng ĐH
- Chi tiết các PO và khách hàng bị trễ

**Nhóm II: Kế hoạch sản xuất** (10 câu hỏi)
- Tỷ lệ hoàn thành KHSX (toàn khối, xưởng, tổ, cá nhân)
- Phân tích hàng không hoàn thành KHSX
- Chi tiết các Bag, PO hàng bị trễ
- Số lượng packing theo tháng nhận đơn
- Số lượng hàng nằm trong từng công đoạn
- Thời gian đồng bộ finding

**Speaker note**: "Bộ báo cáo KHSX được xây dựng để trả lời 20 câu hỏi này. Mình sẽ trình bày cách 4 dashboard trả lời từng nhóm câu hỏi."

---

## PHẦN GIỚI THIỆU (3 slides)

### Slide 6: Mục đích & ý nghĩa
**Tiêu đề**: Mục đích và ý nghĩa của bộ báo cáo

**Nội dung**:

**Với Giám đốc khối sản xuất**:
- ✅ Nhìn toàn cảnh, ra quyết định nhanh
- ✅ Đánh giá hiệu quả thực hiện kế hoạch
- ✅ Xác định vấn đề và ưu tiên xử lý

**Với phòng Kế hoạch sản xuất**:
- ✅ Chủ động điều phối kế hoạch & năng lực xưởng/tổ
- ✅ Phối hợp với Kinh doanh về tình trạng đơn hàng
- ✅ Điều chỉnh kế hoạch kịp thời

**Với Xưởng/Tổ/Cá nhân**:
- ✅ Biết rõ KPI mình chịu trách nhiệm
- ✅ Theo dõi tình trạng hiện tại
- ✅ Xác định nguyên nhân và cải thiện

---

### Slide 7: Lưu ý về dữ liệu
**Tiêu đề**: Đảm bảo tính nhất quán của dữ liệu

**Nội dung** (icon + text):
- ✅ Dữ liệu được lấy từ hệ thống sản xuất
- ✅ Dữ liệu được chuẩn hóa và đảm bảo nhất quán
- ✅ Tất cả dashboard dùng chung nguồn dữ liệu
- ✅ Dữ liệu được cập nhật hàng ngày

**Thông điệp chính**: "Một nguồn dữ liệu - Nhiều dashboard - Số liệu nhất quán"

**Speaker note**: "Điểm quan trọng: Tất cả dashboard dùng chung nguồn dữ liệu, đảm bảo số liệu nhất quán. Khi anh/chị xem cùng một chỉ số ở các dashboard khác nhau, số liệu sẽ giống nhau. Dữ liệu được cập nhật hàng ngày để đảm bảo tính cập nhật."

---

### Slide 8: Tổng quan 4 Dashboard
**Tiêu đề**: Bản đồ quản trị KHSX

**Nội dung**: Sơ đồ 4 dashboard với mũi tên kết nối

```
┌─────────────────────────────────┐
│  1. Kế hoạch sản xuất mới       │
│  "KHSX được xây như thế nào?"    │
└──────────────┬──────────────────┘
               │
               ▼
┌─────────────────────────────────┐
│  2. Tỷ lệ đáp ứng               │
│  "Đáp ứng đơn hàng đến mức nào?"│
└──────────────┬──────────────────┘
               │
               ▼
┌─────────────────────────────────┐
│  3. Leadtime                    │
│  "Thời gian sản xuất ra sao?"   │
└──────────────┬──────────────────┘
               │
               ▼
┌─────────────────────────────────┐
│  4. Tiến độ sản xuất            │
│  "Bag đang ở đâu?"              │
└─────────────────────────────────┘
```

**Speaker note**: "4 dashboard tạo thành một câu chuyện quản trị hoàn chỉnh: Từ kế hoạch → đáp ứng → leadtime → tiến độ. Mỗi dashboard trả lời một nhóm câu hỏi cụ thể."

---

## PHẦN DASHBOARD 1: KẾ HOẠCH SẢN XUẤT MỚI (4 slides)

### Slide 9: Dashboard 1 - Mục tiêu & câu hỏi chính
**Tiêu đề**: Dashboard 1: Kế hoạch sản xuất mới

**Mục tiêu**: 
Trả lời câu hỏi: **"KHSX được xây như thế nào? Tỷ lệ hoàn thành ra sao?"**

**Câu hỏi chính**:
- ✅ Tỷ lệ hoàn thành KHSX ở mức nào? (toàn khối, xưởng, tổ, cá nhân)
- ✅ Số lượng packing theo tháng nhận đơn là bao nhiêu?
- ✅ Số lượng hàng không hoàn thành KHSX của từng xưởng/tổ/cá nhân?

**Trả lời câu hỏi nhóm II**: (1-6, 8-9)

---

### Slide 10: Dashboard 1 - Screenshot tổng quan
**Tiêu đề**: Giao diện Dashboard 1

**Nội dung**: 
- [Screenshot dashboard với các khu vực được đánh dấu]
- Khu vực 1: KPI chính - Tỷ lệ hoàn thành KHSX
- Khu vực 2: Chart plan vs actual theo thời gian/xưởng
- Khu vực 3: Bảng chi tiết theo xưởng/tổ

**Speaker note**: "Đây là giao diện tổng quan của dashboard. Mình sẽ chỉ các khu vực quan trọng và cách sử dụng."

---

### Slide 11: Dashboard 1 - Use case minh họa
**Tiêu đề**: Use case: Họp kế hoạch tháng

**Scenario**: 
"Họp kế hoạch tháng, cần đánh giá tình trạng hoàn thành KHSX"

**Các bước thực hiện**:
1. 📊 Xem tổng quan tỷ lệ hoàn thành KHSX toàn khối
2. 🔍 Drill-down từ tổng khối → xưởng → tổ → cá nhân
3. 📅 Chọn 1 tháng cụ thể, xem xưởng/tổ nào không hoàn thành KHSX
4. 🔗 Link sang chi tiết bag/PO để phân tích nguyên nhân

**Speaker note**: "Mình sẽ minh họa bằng một use case thực tế: Họp kế hoạch tháng. Khi họp, anh/chị cần đánh giá tình trạng hoàn thành kế hoạch. Dashboard này giúp anh/chị làm điều đó một cách nhanh chóng và chính xác."

---

### Slide 12: Dashboard 1 - Thông điệp
**Tiêu đề**: Khi nào sử dụng Dashboard 1?

**Thông điệp chính**:
- 📅 Dashboard này dùng để **họp kế hoạch định kỳ** (tuần/tháng)
- 📊 Rà soát **khoảng cách giữa kế hoạch và thực tế**
- 🎯 Xác định xưởng/tổ/cá nhân cần hỗ trợ

**Đối tượng sử dụng**:
- Ban Giám đốc khối sản xuất
- Phòng Kế hoạch sản xuất
- Trưởng xưởng/Tổ trưởng

---

## PHẦN DASHBOARD 2: TỶ LỆ ĐÁP ỨNG (4 slides)

### Slide 13: Dashboard 2 - Mục tiêu & câu hỏi chính
**Tiêu đề**: Dashboard 2: Tỷ lệ đáp ứng

**Mục tiêu**: 
Trả lời câu hỏi: **"Chúng ta đáp ứng đơn hàng cho Kinh doanh đến mức nào? Theo xưởng/tổ/cá nhân?"**

**Câu hỏi chính**:
- ✅ Sản lượng đơn hàng theo kế hoạch của Kinh doanh là bao nhiêu?
- ✅ Sản lượng đơn hàng đã nhận được là bao nhiêu?
- ✅ Tỷ lệ đáp ứng đơn hàng cho Kinh doanh là bao nhiêu?
- ✅ Tỷ lệ đáp ứng theo từng xưởng/tổ/cá nhân?
- ✅ Nguyên nhân không đáp ứng đơn hàng?
- ✅ Chi tiết các PO và khách hàng bị trễ?

**Trả lời câu hỏi nhóm I**: (1-5, 7-10)

---

### Slide 14: Dashboard 2 - Screenshot tổng quan
**Tiêu đề**: Giao diện Dashboard 2

**Nội dung**: 
- [Screenshot dashboard với các khu vực được đánh dấu]
- Khu vực 1: KPI tổng - Tỷ lệ đáp ứng đơn hàng
- Khu vực 2: Bảng/Matrix - Tỷ lệ đáp ứng theo xưởng, tổ, cá nhân
- Khu vực 3: Top khách hàng/PO bị trễ

---

### Slide 15: Dashboard 2 - Use case minh họa
**Tiêu đề**: Use case: Trao đổi với Kinh doanh

**Scenario**: 
"Kinh doanh hỏi về tình trạng đơn hàng của khách hàng quan trọng"

**Các bước thực hiện**:
1. 📊 Xem tổng quan tỷ lệ đáp ứng đơn hàng theo kỳ (tháng/tuần)
2. 🔍 Lọc theo khách hàng quan trọng
3. 📋 Xem tỷ lệ đáp ứng và danh sách PO trễ
4. 🔎 Phân tích nguyên nhân trễ (theo trạng thái, công đoạn)

**Speaker note**: "Dashboard Tỷ lệ đáp ứng là công cụ để anh/chị trao đổi với phòng Kinh doanh về tình trạng đơn hàng. Khi Kinh doanh hỏi 'Đơn hàng của khách hàng X đã xong chưa?', anh/chị có thể mở dashboard này và trả lời ngay với số liệu chính xác."

---

### Slide 16: Dashboard 2 - Thông điệp
**Tiêu đề**: Khi nào sử dụng Dashboard 2?

**Thông điệp chính**:
- 🤝 Dashboard này là **ngôn ngữ chung** giữa Khối sản xuất và Kinh doanh
- 📞 Trao đổi về đơn hàng đáp ứng/không đáp ứng
- 📊 Đánh giá khả năng đáp ứng đơn hàng

**Đối tượng sử dụng**:
- Ban Giám đốc khối sản xuất
- Phòng Kế hoạch sản xuất
- Đại diện Kinh doanh
- Trưởng xưởng/Tổ trưởng

---

## PHẦN DASHBOARD 3: LEADTIME (4 slides)

### Slide 17: Dashboard 3 - Mục tiêu & câu hỏi chính
**Tiêu đề**: Dashboard 3: Leadtime

**Mục tiêu**: 
Trả lời câu hỏi: **"Thời gian từ SO đến Packing/Invoice ra sao? Khâu nào kéo dài?"**

**Câu hỏi chính**:
- ✅ Leadtime sản xuất và giao hàng từ lúc nhận SO đến Packing là bao lâu?
- ✅ Leadtime của từng công đoạn (Finding, Casting, Packing, Invoice)?
- ✅ Công đoạn nào đang là bottleneck (nghẽn cổ chai)?
- ✅ Thời gian đồng bộ finding và thời gian In Out khâu Finding?

**Trả lời câu hỏi nhóm I (6) và nhóm II (7, 10)**

---

### Slide 18: Dashboard 3 - Screenshot tổng quan
**Tiêu đề**: Giao diện Dashboard 3

**Nội dung**: 
- [Screenshot dashboard với các khu vực được đánh dấu]
- Khu vực 1: Biểu đồ phân bố leadtime theo xưởng/tổ/công đoạn
- Khu vực 2: Highlight công đoạn có leadtime bất thường
- Khu vực 3: Bảng chi tiết leadtime theo bag/PO

---

### Slide 19: Dashboard 3 - Use case minh họa
**Tiêu đề**: Use case: Phân tích nguyên nhân trễ

**Scenario**: 
"Tìm hiểu vì sao một nhóm đơn hàng bị trễ"

**Các bước thực hiện**:
1. 📊 Xem tổng quan leadtime theo công đoạn
2. 🔍 Xác định công đoạn nào có leadtime bất thường (dài hơn bình thường)
3. 🔎 Drill-down vào công đoạn đó để xem chi tiết
4. 💡 Phân tích nguyên nhân và đề xuất giải pháp

**Speaker note**: "Dashboard Leadtime giúp anh/chị trả lời câu hỏi: Tại sao đơn hàng lại mất nhiều thời gian? Công đoạn nào đang là nghẽn cổ chai? Khi phát hiện một nhóm đơn hàng bị trễ, anh/chị có thể dùng dashboard này để tìm ra nguyên nhân."

---

### Slide 20: Dashboard 3 - Thông điệp
**Tiêu đề**: Khi nào sử dụng Dashboard 3?

**Thông điệp chính**:
- 🔍 Dashboard này dùng để **phát hiện bottleneck quy trình**
- ⏱️ Không chỉ xem tổng leadtime, mà còn phân tích từng công đoạn
- 🎯 Tối ưu hóa thời gian sản xuất

**Đối tượng sử dụng**:
- Ban Giám đốc khối sản xuất
- Phòng Kế hoạch sản xuất
- Trưởng xưởng/Tổ trưởng

---

## PHẦN DASHBOARD 4: TIẾN ĐỘ SẢN XUẤT (4 slides)

### Slide 21: Dashboard 4 - Mục tiêu & câu hỏi chính
**Tiêu đề**: Dashboard 4: Tiến độ sản xuất

**Mục tiêu**: 
Trả lời câu hỏi: **"Hiện giờ bag đang nằm ở đâu trong quy trình? WIP thế nào?"**

**Câu hỏi chính**:
- ✅ Số lượng bag đang nằm ở từng công đoạn?
- ✅ Trạng thái sync Finding/Casting/Packing của các bag?
- ✅ WIP (hàng đang sản xuất) theo xưởng/tổ?
- ✅ Chi tiết các Bag, PO hàng bị trễ trong từng công đoạn?
- ✅ Phân tích tỷ lệ và số lượng hàng không hoàn thành KHSX?

**Trả lời câu hỏi nhóm II (4-5, 9-10) và nhóm I (9-10)**

---

### Slide 22: Dashboard 4 - Screenshot tổng quan
**Tiêu đề**: Giao diện Dashboard 4

**Nội dung**: 
- [Screenshot dashboard với các khu vực được đánh dấu]
- Khu vực 1: Overview WIP - Số lượng bag theo công đoạn, trạng thái
- Khu vực 2: Bảng chi tiết - Danh sách bag/PO trễ theo từng công đoạn, xưởng, tổ

---

### Slide 23: Dashboard 4 - Use case minh họa
**Tiêu đề**: Use case: Quản lý vận hành hàng ngày

**Scenario**: 
"Mỗi sáng, trưởng xưởng cần biết hôm nay cần ưu tiên xử lý bag nào"

**Các bước thực hiện**:
1. 📊 Xem tổng quan WIP: Số lượng bag theo công đoạn, trạng thái
2. 🔍 Lọc theo xưởng/tổ của mình
3. 📋 Xem danh sách bag/PO trễ cần ưu tiên
4. 🎯 Xác định công đoạn nào cần tập trung xử lý

**Speaker note**: "Dashboard Tiến độ sản xuất là công cụ vận hành hàng ngày. Mỗi sáng, trưởng xưởng có thể mở dashboard này để xem: Hôm nay có bao nhiêu bag đang ở công đoạn của mình? Bag nào đang bị trễ cần ưu tiên? Công đoạn nào đang có nhiều hàng chờ xử lý?"

---

### Slide 24: Dashboard 4 - Thông điệp
**Tiêu đề**: Khi nào sử dụng Dashboard 4?

**Thông điệp chính**:
- 📅 Dashboard này là **bảng điều khiển vận hành hàng ngày** cho xưởng/tổ
- 🔧 Công cụ quản lý WIP và ưu tiên xử lý
- 📊 Giám sát tình trạng sản xuất real-time

**Đối tượng sử dụng**:
- Trưởng xưởng/Tổ trưởng (sử dụng hàng ngày)
- Phòng Kế hoạch sản xuất
- Ban Giám đốc khối sản xuất

---

## PHẦN THỐNG NHẤT NGUYÊN TẮC (3 slides)

### Slide 25: Định nghĩa các KPI chính
**Tiêu đề**: Định nghĩa chung các KPI chính

**Nội dung**:

**1. Tỷ lệ đáp ứng đơn hàng**
- Công thức: (Số lượng đã packing/invoice / Số lượng kế hoạch) × 100%
- Ý nghĩa: Phần trăm đơn hàng đã được hoàn thành so với kế hoạch

**2. Tỷ lệ hoàn thành KHSX**
- Công thức: (Số lượng thực tế / Số lượng kế hoạch) × 100%
- Ý nghĩa: Phần trăm kế hoạch sản xuất đã được hoàn thành

**3. Leadtime**
- Định nghĩa: Thời gian từ mốc A đến mốc B (ví dụ: từ SO đến Packing)
- Đơn vị: Ngày

**4. WIP (Work In Process)**
- Định nghĩa: Số lượng bag đang trong quá trình sản xuất (chưa packing)
- Đơn vị: Số lượng bag

---

### Slide 26: Nguyên tắc filter
**Tiêu đề**: Cách sử dụng filter hiệu quả

**Nội dung**:

**Filter theo thời gian**
- Mục đích: Xem kết quả trong một khoảng thời gian cụ thể
- Cách sử dụng: Chọn kỳ phân tích (tháng, tuần, ngày) từ slicer
- ⚠️ Lưu ý: Đảm bảo chọn cùng một kỳ khi so sánh giữa các dashboard

**Filter theo xưởng/tổ**
- Mục đích: Xem kết quả của đơn vị mình
- Cách sử dụng: Chọn xưởng/tổ từ slicer
- ✅ Có thể chọn nhiều xưởng/tổ để so sánh

**Filter theo khách hàng/PO**
- Mục đích: Xem chi tiết một đơn hàng cụ thể
- Cách sử dụng: Chọn khách hàng/PO từ slicer hoặc tìm kiếm
- ✅ Khi filter theo PO, có thể drill-down đến bag level

**⚠️ Lưu ý chung**: Tránh kết hợp nhiều filter cùng lúc có thể gây hiểu nhầm

---

### Slide 27: Quy trình yêu cầu thay đổi
**Tiêu đề**: Quy trình yêu cầu thay đổi

**Khi phát hiện số liệu bất hợp lý hoặc thiếu**:

1. **Ghi lại vấn đề cụ thể**:
   - Số liệu nào bất hợp lý?
   - Ở dashboard nào?
   - Thời điểm nào?
   - So sánh với nguồn nào?

2. **Liên hệ team DA**:
   - Qua email: [email]
   - Qua channel: [channel]
   - Template: [template]

3. **Team DA sẽ**:
   - Kiểm tra và xác minh vấn đề
   - Phản hồi trong vòng [thời gian]
   - Cập nhật nếu cần

**Khi cần thêm chỉ số/visual mới**:
- Mô tả yêu cầu cụ thể
- Liên hệ team DA
- Team DA đánh giá và lên kế hoạch triển khai

---

## PHẦN KẾT THÚC (3 slides)

### Slide 28: Tổng kết
**Tiêu đề**: Tổng kết

**Nội dung** (bullet points):
- ✅ Bộ báo cáo trả lời được các câu hỏi I & II về Kế hoạch sản xuất và đáp ứng đơn hàng
- ✅ Mỗi dashboard có vai trò riêng trong câu chuyện quản trị
- ✅ Tất cả dashboard dùng chung nguồn dữ liệu, đảm bảo nhất quán
- ✅ Cách yêu cầu cải tiến và mở rộng

**4 Dashboard**:
1. Kế hoạch sản xuất mới → Đánh giá hoàn thành kế hoạch
2. Tỷ lệ đáp ứng → Đo mức độ đáp ứng đơn hàng
3. Leadtime → Phát hiện bottleneck quy trình
4. Tiến độ sản xuất → Quản lý vận hành hàng ngày

---

### Slide 29: Bước tiếp theo
**Tiêu đề**: Bước tiếp theo

**Kế hoạch triển khai**:

1. **Pilot phase** (2-4 tuần):
   - Run pilot với 1-2 xưởng/tổ
   - Ghi nhận thêm yêu cầu từ người dùng
   - Thu thập feedback

2. **Cải tiến**:
   - Điều chỉnh KPI/visual dựa trên feedback
   - Fix bugs và cải thiện UX

3. **Mở rộng**:
   - Mở rộng cho toàn bộ khối sản xuất sau khi pilot thành công
   - Training cho người dùng mới

---

### Slide 30: Q&A & Cảm ơn
**Tiêu đề**: Câu hỏi và thảo luận

**Nội dung**:
- 💬 Câu hỏi và thảo luận
- 🙏 Cảm ơn mọi người đã tham dự
- 📧 Thông tin liên hệ team DA:
  - Email: [email]
  - Channel: [channel]

**Speaker note**: "Cảm ơn anh/chị đã dành thời gian tham dự buổi trình bày. Mình rất mong nhận được phản hồi và góp ý từ anh/chị. Bước tiếp theo, mình đề xuất chạy thử với 1-2 xưởng/tổ trong 2-4 tuần để thu thập thêm feedback trước khi mở rộng cho toàn bộ khối sản xuất."

---

## GHI CHÚ CHO NGƯỜI TẠO SLIDE

### Màu sắc đề xuất
- Primary color: Xanh dương (#1E88E5) - cho tiêu đề và KPI
- Secondary color: Xanh lá (#43A047) - cho thành công/đúng hạn
- Warning color: Cam (#FB8C00) - cho cảnh báo/trễ
- Danger color: Đỏ (#E53935) - cho lỗi/trễ nghiêm trọng
- Neutral: Xám (#757575) - cho text phụ

### Font chữ
- Tiêu đề: Arial/Bold, 32-36pt
- Phụ đề: Arial/Bold, 24-28pt
- Body text: Arial/Regular, 18-20pt
- Speaker notes: Arial/Regular, 12pt

### Layout
- Sử dụng grid layout để đảm bảo nhất quán
- Khoảng cách giữa các element: 20-30px
- Margin: 40-50px từ các cạnh

### Icons
- Sử dụng icons đơn giản, dễ hiểu
- Nhất quán về style (outline hoặc filled)
- Kích thước: 24-32px

---

**Tài liệu này được tạo từ**: `khsx_bi_presentation_plan.md`
**Ngày tạo**: [Ngày]
**Phiên bản**: 1.0
