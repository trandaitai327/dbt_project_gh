# Kế hoạch trình bày bộ báo cáo BI Kế hoạch sản xuất (KHSX)

## Bối cảnh & mục tiêu buổi trình bày

### Bối cảnh

Doanh nghiệp hoạt động trong lĩnh vực sản xuất và kinh doanh trang sức, với quy trình vận hành từ đơn hàng bán (SO) → đơn hàng sản xuất (PO) → hóa đơn (Invoice). 

Đây là buổi trình bày đầu tiên về **bộ dashboard KHSX mới** với số lượng người tham dự > 8 người, đến từ nhiều phòng ban khác nhau:
- Ban Giám đốc khối sản xuất
- Phòng Kế hoạch sản xuất
- Đại diện các Xưởng/Tổ
- Đại diện phòng Kinh doanh

Vì đây là buổi trình bày đầu tiên, không phải ai cũng nắm rõ nội dung từng dashboard. Thời lượng buổi họp dự kiến 2-3 giờ, nên nội dung cần **cô đọng, tập trung vào mục đích và cách sử dụng** thay vì đi sâu vào từng visual chi tiết.

### Vấn đề hiện tại

Hiện tại, khối sản xuất gặp khó khăn trong việc trả lời nhanh các câu hỏi quan trọng:
- Tỷ lệ đáp ứng đơn hàng cho Kinh doanh đến mức nào?
- Leadtime từ khi nhận SO đến Packing/Invoice là bao lâu?
- Nguyên nhân không đáp ứng đơn hàng theo từng xưởng/tổ/cá nhân?
- Tỷ lệ hoàn thành kế hoạch sản xuất ra sao?
- Số lượng hàng đang nằm ở từng công đoạn (WIP)?

### Mục tiêu buổi họp

1. **Thống nhất câu hỏi nghiệp vụ trọng tâm** về Kế hoạch sản xuất & đáp ứng đơn hàng (theo danh sách câu hỏi I & II đã được Giám đốc khối sản xuất xác định).

2. **Giới thiệu vai trò và cách sử dụng 4 dashboard**:
   - Kế hoạch sản xuất mới
   - Tỷ lệ đáp ứng
   - Leadtime
   - Tiến độ sản xuất
   
   Trình bày theo một câu chuyện thống nhất từ SO → sản xuất → giao hàng.

3. **Thống nhất nguyên tắc sử dụng báo cáo BI** cho khối sản xuất:
   - Định nghĩa các chỉ số (KPI)
   - Cách sử dụng filter
   - Cách đặt câu hỏi và yêu cầu cải tiến

---

## Đối tượng tham dự & thông điệp chính

### Đối tượng tham dự

- Ban Giám đốc khối sản xuất
- Phòng Kế hoạch sản xuất
- Đại diện các Xưởng/Tổ
- Đại diện phòng Kinh doanh

### Thông điệp chính muốn người tham dự mang về

1. **Có một bộ báo cáo KHSX chuẩn hóa, thống nhất** giúp trả lời hầu hết các câu hỏi về:
   - Sản lượng đơn hàng
   - Tỷ lệ đáp ứng đơn hàng
   - Leadtime sản xuất và giao hàng
   - Tỷ lệ hoàn thành kế hoạch sản xuất
   - Tình trạng WIP (hàng đang sản xuất)

2. **Mỗi dashboard có một vai trò rõ ràng** trong câu chuyện quản trị:
   - **Kế hoạch sản xuất mới**: Nhìn tổng thể kế hoạch và khả năng hoàn thành
   - **Tỷ lệ đáp ứng**: Đo mức độ đáp ứng đơn hàng cho Kinh doanh
   - **Leadtime**: Phân tích thời gian từ nhận SO đến các mốc quan trọng
   - **Tiến độ sản xuất**: Theo dõi WIP và trạng thái từng bag/PO

3. **Cả khối sản xuất & kinh doanh cùng dùng chung bộ định nghĩa** (KPI) để trao đổi, tránh hiểu nhầm về số liệu.

---

## Phạm vi & câu hỏi nghiệp vụ trọng tâm

### Phạm vi

Buổi trình bày tập trung vào **bộ báo cáo KHSX gồm 4 dashboard**, không đi sâu vào các báo cáo khác như:
- Báo cáo tồn kho
- Báo cáo bán hàng
- Báo cáo tài chính

### Câu hỏi nghiệp vụ trọng tâm

Bộ báo cáo KHSX được xây dựng để trả lời các câu hỏi sau:

#### I. Sản lượng đơn hàng và chỉ số đáp ứng đơn hàng

1. Sản lượng ĐH theo KH của KD
2. Sản lượng ĐH đã nhận được của KD
3. Tỷ lệ đáp ứng ĐH cho kinh doanh
4. Tỷ lệ đáp ứng ĐH của từng xưởng
5. Tỷ lệ đáp ứng ĐH của từng tổ
6. Leadtime sản xuất và giao hàng từ lúc nhận SO - Packing
7. Số lượng invoice
8. Số lượng sản xuất packing
9. Nguyên nhân không đáp ứng ĐH của từng xưởng và từng tổ
10. Chi tiết các PO và khách hàng bị trễ ĐH

#### II. Kế hoạch sản xuất

1. Tỷ lệ hoàn thành KHSX
2. Tỷ lệ hoàn thành KHSX của từng xưởng
3. Tỷ lệ hoàn thành KHSX của từng tổ
4. Phân tích tỷ lệ và số lượng hàng không hoàn thành KHSX của xưởng
5. Phân tích tỷ lệ và số lượng hàng không hoàn thành KHSX của tổ
6. Phân tích tỷ lệ và số lượng hàng không hoàn thành KHSX của cá nhân
7. Chi tiết các Bag, PO hàng bị trễ trong từng công đoạn
8. Số lượng packing theo tháng nhận đơn
9. Số lượng hàng nằm trong từng công đoạn
10. Thời gian đồng bộ finding và thời gian In Out khâu Finding

### Mapping nhanh câu hỏi với Dashboard

- **Dashboard 1 - Kế hoạch sản xuất mới**: Trả lời câu hỏi nhóm II (1-6, 8-9)
- **Dashboard 2 - Tỷ lệ đáp ứng**: Trả lời câu hỏi nhóm I (1-5, 7-10)
- **Dashboard 3 - Leadtime**: Trả lời câu hỏi nhóm I (6) và nhóm II (7, 10)
- **Dashboard 4 - Tiến độ sản xuất**: Trả lời câu hỏi nhóm II (4-5, 9-10) và nhóm I (9-10)

---

## Bộ dashboard KHSX & vai trò

### Dashboard 1: Kế hoạch sản xuất mới

**Mục tiêu**: Trả lời câu hỏi "KHSX được xây như thế nào? Tỷ lệ hoàn thành ra sao?"

**Câu hỏi chính**:
- Tỷ lệ hoàn thành KHSX ở mức nào? (toàn khối, từng xưởng, từng tổ, từng cá nhân)
- Số lượng packing theo tháng nhận đơn là bao nhiêu?
- Số lượng hàng không hoàn thành KHSX của từng xưởng/tổ/cá nhân?

**Đối tượng sử dụng**:
- Ban Giám đốc khối sản xuất: Đánh giá tổng thể hiệu quả thực hiện kế hoạch
- Phòng Kế hoạch sản xuất: Điều phối và điều chỉnh kế hoạch
- Trưởng xưởng/Tổ trưởng: Theo dõi tiến độ hoàn thành kế hoạch của đơn vị mình

**Thông điệp**: Dashboard này dùng để họp kế hoạch định kỳ (tuần/tháng), rà soát khoảng cách giữa kế hoạch và thực tế.

### Dashboard 2: Tỷ lệ đáp ứng

**Mục tiêu**: Trả lời câu hỏi "Chúng ta đáp ứng đơn hàng cho Kinh doanh đến mức nào? Theo xưởng/tổ/cá nhân?"

**Câu hỏi chính**:
- Sản lượng đơn hàng theo kế hoạch của Kinh doanh là bao nhiêu?
- Sản lượng đơn hàng đã nhận được là bao nhiêu?
- Tỷ lệ đáp ứng đơn hàng cho Kinh doanh là bao nhiêu?
- Tỷ lệ đáp ứng theo từng xưởng/tổ/cá nhân?
- Nguyên nhân không đáp ứng đơn hàng?
- Chi tiết các PO và khách hàng bị trễ?

**Đối tượng sử dụng**:
- Ban Giám đốc khối sản xuất: Đánh giá khả năng đáp ứng đơn hàng
- Phòng Kế hoạch sản xuất: Phối hợp với Kinh doanh về tình trạng đơn hàng
- Đại diện Kinh doanh: Trao đổi với Sản xuất về tình trạng đơn hàng
- Trưởng xưởng/Tổ trưởng: Xác định trách nhiệm và nguyên nhân không đáp ứng

**Thông điệp**: Dashboard này là ngôn ngữ chung giữa Khối sản xuất và Kinh doanh khi bàn về đơn hàng đáp ứng/không đáp ứng.

### Dashboard 3: Leadtime

**Mục tiêu**: Trả lời câu hỏi "Thời gian từ SO đến Packing/Invoice ra sao? Khâu nào kéo dài?"

**Câu hỏi chính**:
- Leadtime sản xuất và giao hàng từ lúc nhận SO đến Packing là bao lâu?
- Leadtime của từng công đoạn (Finding, Casting, Packing, Invoice)?
- Công đoạn nào đang là bottleneck (nghẽn cổ chai)?
- Thời gian đồng bộ finding và thời gian In Out khâu Finding?

**Đối tượng sử dụng**:
- Ban Giám đốc khối sản xuất: Đánh giá hiệu quả quy trình sản xuất
- Phòng Kế hoạch sản xuất: Xác định công đoạn cần cải thiện
- Trưởng xưởng/Tổ trưởng: Tối ưu hóa thời gian sản xuất

**Thông điệp**: Dashboard này dùng để phát hiện bottleneck quy trình, không chỉ xem tổng leadtime.

### Dashboard 4: Tiến độ sản xuất

**Mục tiêu**: Trả lời câu hỏi "Hiện giờ bag đang nằm ở đâu trong quy trình? WIP thế nào?"

**Câu hỏi chính**:
- Số lượng bag đang nằm ở từng công đoạn?
- Trạng thái sync Finding/Casting/Packing của các bag?
- WIP (hàng đang sản xuất) theo xưởng/tổ?
- Chi tiết các Bag, PO hàng bị trễ trong từng công đoạn?
- Phân tích tỷ lệ và số lượng hàng không hoàn thành KHSX?

**Đối tượng sử dụng**:
- Trưởng xưởng/Tổ trưởng: Quản lý vận hành hàng ngày
- Phòng Kế hoạch sản xuất: Điều phối và ưu tiên xử lý
- Ban Giám đốc khối sản xuất: Giám sát tình trạng sản xuất

**Thông điệp**: Dashboard này là bảng điều khiển vận hành hàng ngày cho xưởng/tổ.

---

## Agenda & Timeline chi tiết

### Tổng quan thời lượng (2.5-3 giờ)

| Phần | Nội dung | Thời gian |
|------|----------|-----------|
| Phần 0 | Check-in & Ice-breaker | 10 phút |
| Phần 1 | Bối cảnh, mục đích, ý nghĩa & phạm vi | 20 phút |
| Phần 2 | Giới thiệu bộ báo cáo KHSX & vai trò từng dashboard | 15 phút |
| Phần 3 | Walkthrough chi tiết theo use case (4 dashboard) | 90-100 phút |
| Phần 4 | Thống nhất cách sử dụng báo cáo BI | 15 phút |
| Phần 5 | Hỏi đáp, thu thập feedback & định hướng bước tiếp theo | 20-30 phút |

### Timeline chi tiết

#### 0'-10' - Check-in & Ice-breaker

**Mục tiêu**: Tạo không khí cởi mở, nhấn mạnh đây là buổi cùng nhau trao đổi chứ không chỉ demo.

**Nội dung**:
- Chào mừng và giới thiệu nhanh bản thân và team DA
- Giới thiệu sơ lược về mục đích buổi họp
- Khuyến khích mọi người đặt câu hỏi và chia sẻ ý kiến trong suốt buổi trình bày

**Speaker notes**:
- "Chào mừng anh/chị đến với buổi trình bày về bộ báo cáo BI Kế hoạch sản xuất. Đây là buổi trình bày đầu tiên, nên mình rất mong nhận được phản hồi và góp ý từ anh/chị để bộ báo cáo ngày càng phù hợp với nhu cầu thực tế."

#### 10'-30' - Bối cảnh, mục đích, ý nghĩa & phạm vi

**Slide 1: Bối cảnh vận hành**
- Chuỗi vận hành: SO → PO → Sản xuất → Packing → Invoice
- Vai trò của từng bộ phận trong chuỗi

**Slide 2: Mục đích**
- Trình bày mục đích: Trả lời nhóm câu hỏi I & II về:
  - Sản lượng đơn hàng
  - Tỷ lệ đáp ứng đơn hàng
  - Leadtime sản xuất và giao hàng
  - Tỷ lệ hoàn thành KHSX
  - Tình trạng WIP

**Slide 3: Ý nghĩa**
- **Với Giám đốc khối sản xuất**: Nhìn toàn cảnh, ra quyết định nhanh
- **Với phòng Kế hoạch**: Chủ động điều phối kế hoạch & năng lực xưởng/tổ
- **Với Xưởng/Tổ/Cá nhân**: Biết rõ KPI mình chịu trách nhiệm & tình trạng hiện tại

**Slide 4: Phạm vi**
- Tập trung vào bộ báo cáo KHSX (4 dashboard)
- Không đi sâu các báo cáo khác (tồn kho, bán hàng, v.v.)

**Slide 5: Lưu ý quan trọng về dữ liệu** (chỉ nói ngắn gọn 2-3 phút)
- Dữ liệu được lấy từ hệ thống sản xuất, được chuẩn hóa và đảm bảo nhất quán
- Tất cả các dashboard dùng chung nguồn dữ liệu, đảm bảo số liệu thống nhất
- Dữ liệu được cập nhật hàng ngày (hoặc theo tần suất đã thống nhất)

**Speaker notes**:
- "Trước khi đi vào chi tiết từng dashboard, mình muốn nhấn mạnh một điểm quan trọng: Tất cả các dashboard đều dùng chung một nguồn dữ liệu đã được chuẩn hóa. Điều này đảm bảo khi anh/chị xem cùng một chỉ số ở các dashboard khác nhau, số liệu sẽ nhất quán. Dữ liệu được cập nhật hàng ngày để đảm bảo tính cập nhật."

#### 30'-45' - Giới thiệu bộ báo cáo KHSX & vai trò từng dashboard

**Slide: Tổng quan 4 dashboard - Bản đồ quản trị KHSX**

Trình bày 4 dashboard như một "bản đồ quản trị KHSX":

1. **Kế hoạch sản xuất mới**: Trả lời "KHSX được xây như thế nào? Tỷ lệ hoàn thành ra sao?"
2. **Tỷ lệ đáp ứng**: Trả lời "Chúng ta đáp ứng đơn hàng cho Kinh doanh đến mức nào? Theo xưởng/tổ/cá nhân?"
3. **Leadtime**: Trả lời "Thời gian từ SO đến Packing/Invoice ra sao? Khâu nào kéo dài?"
4. **Tiến độ sản xuất**: Trả lời "Hiện giờ bag đang nằm ở đâu trong quy trình? WIP thế nào?"

**Nhấn mạnh**: Mỗi dashboard có mục tiêu và câu hỏi chính riêng, tránh dùng sai mục đích.

**Speaker notes**:
- "Bộ báo cáo KHSX gồm 4 dashboard, mỗi dashboard trả lời một nhóm câu hỏi cụ thể. Mình sẽ trình bày từng dashboard theo thứ tự từ kế hoạch → đáp ứng → leadtime → tiến độ, tạo thành một câu chuyện quản trị hoàn chỉnh."

#### 45'-135' - Walkthrough chi tiết 4 dashboard theo use case

Chia thành 4 mini-phần, mỗi phần 20-25 phút, trình bày theo 1-2 use case cụ thể thay vì đi hết mọi visual.

##### Dashboard 1 - Kế hoạch sản xuất mới (20-25 phút)

**Liên kết với câu hỏi**: Nhóm II (1-6, 8-9)

**Slide 1: Mục tiêu & câu hỏi chính**
- Tỷ lệ hoàn thành KHSX (toàn khối, từng xưởng, từng tổ, từng cá nhân)
- Số lượng packing theo tháng nhận đơn
- Số lượng hàng không hoàn thành KHSX

**Slide 2: Screenshot tổng quan dashboard**
- Đánh dấu các khu vực quan trọng:
  - KPI chính: Tỷ lệ hoàn thành KHSX
  - Chart plan vs actual theo thời gian/xưởng
  - Bảng chi tiết theo xưởng/tổ

**Slide 3: Use case minh họa**
- **Scenario**: "Họp kế hoạch tháng, cần đánh giá tình trạng hoàn thành KHSX"
- **Các bước**:
  1. Xem tổng quan tỷ lệ hoàn thành KHSX toàn khối
  2. Drill-down từ tổng khối → xưởng → tổ → cá nhân
  3. Chọn 1 tháng cụ thể, xem xưởng/tổ nào không hoàn thành KHSX
  4. Link sang chi tiết bag/PO để phân tích nguyên nhân

**Thông điệp**: Dashboard này dùng để họp kế hoạch định kỳ (tuần/tháng), rà soát khoảng cách giữa kế hoạch và thực tế.

**Speaker notes**:
- "Dashboard Kế hoạch sản xuất mới giúp anh/chị trả lời câu hỏi: Chúng ta đã hoàn thành kế hoạch đến mức nào? Ở đâu chúng ta đang chậm tiến độ? Mình sẽ minh họa bằng một use case thực tế: Họp kế hoạch tháng..."
- Dành 3-5 phút cho câu hỏi mở: "Anh/chị có case thực tế nào muốn mình cùng xem trên dashboard không?"

##### Dashboard 2 - Tỷ lệ đáp ứng (20-25 phút)

**Liên kết với câu hỏi**: Nhóm I (1-5, 7-10)

**Slide 1: Mục tiêu & câu hỏi chính**
- Sản lượng ĐH theo KH, sản lượng ĐH đã nhận
- Tỷ lệ đáp ứng cho Kinh doanh, theo xưởng/tổ
- Số lượng Invoice/Packing
- Nguyên nhân không đáp ứng

**Slide 2: Screenshot tổng quan dashboard**
- Đánh dấu các khu vực quan trọng:
  - KPI tổng: Tỷ lệ đáp ứng đơn hàng
  - Bảng/Matrix: Tỷ lệ đáp ứng theo xưởng, tổ, cá nhân
  - Top khách hàng/PO bị trễ

**Slide 3: Use case minh họa**
- **Scenario**: "Kinh doanh hỏi về tình trạng đơn hàng của khách hàng quan trọng"
- **Các bước**:
  1. Xem tổng quan tỷ lệ đáp ứng đơn hàng theo kỳ (tháng/tuần)
  2. Lọc theo khách hàng quan trọng
  3. Xem tỷ lệ đáp ứng và danh sách PO trễ
  4. Phân tích nguyên nhân trễ (theo trạng thái, công đoạn)

**Thông điệp**: Dashboard này là ngôn ngữ chung giữa Khối sản xuất và Kinh doanh khi bàn về đơn hàng đáp ứng/không đáp ứng.

**Speaker notes**:
- "Dashboard Tỷ lệ đáp ứng là công cụ để anh/chị trao đổi với phòng Kinh doanh về tình trạng đơn hàng. Khi Kinh doanh hỏi 'Đơn hàng của khách hàng X đã xong chưa?', anh/chị có thể mở dashboard này và trả lời ngay..."
- Dành 3-5 phút cho câu hỏi mở: "Anh/chị có khách hàng nào muốn mình cùng xem tình trạng đáp ứng không?"

##### Dashboard 3 - Leadtime (20-25 phút)

**Liên kết với câu hỏi**: Nhóm I (6) và Nhóm II (7, 10)

**Slide 1: Mục tiêu & câu hỏi chính**
- Leadtime sản xuất và giao hàng từ SO đến Packing/Invoice
- Leadtime của từng công đoạn (Finding, Casting, Packing, Invoice)
- Công đoạn nào đang là bottleneck

**Slide 2: Screenshot tổng quan dashboard**
- Đánh dấu các khu vực quan trọng:
  - Biểu đồ phân bố leadtime theo xưởng/tổ/công đoạn
  - Highlight công đoạn có leadtime bất thường
  - Bảng chi tiết leadtime theo bag/PO

**Slide 3: Use case minh họa**
- **Scenario**: "Tìm hiểu vì sao một nhóm đơn hàng bị trễ"
- **Các bước**:
  1. Xem tổng quan leadtime theo công đoạn
  2. Xác định công đoạn nào có leadtime bất thường (dài hơn bình thường)
  3. Drill-down vào công đoạn đó để xem chi tiết
  4. Phân tích nguyên nhân và đề xuất giải pháp

**Thông điệp**: Dashboard này dùng để phát hiện bottleneck quy trình, không chỉ xem tổng leadtime.

**Speaker notes**:
- "Dashboard Leadtime giúp anh/chị trả lời câu hỏi: Tại sao đơn hàng lại mất nhiều thời gian? Công đoạn nào đang là nghẽn cổ chai? Khi phát hiện một nhóm đơn hàng bị trễ, anh/chị có thể dùng dashboard này để tìm ra nguyên nhân..."
- Dành 3-5 phút cho câu hỏi mở: "Anh/chị có nhóm đơn hàng nào đang bị trễ mà muốn mình cùng phân tích leadtime không?"

##### Dashboard 4 - Tiến độ sản xuất (20-25 phút)

**Liên kết với câu hỏi**: Nhóm II (4-5, 9-10) và Nhóm I (9-10)

**Slide 1: Mục tiêu & câu hỏi chính**
- Số lượng bag đang nằm ở từng công đoạn
- Trạng thái sync Finding/Casting/Packing
- WIP theo xưởng/tổ
- Chi tiết các Bag, PO hàng bị trễ

**Slide 2: Screenshot tổng quan dashboard**
- Đánh dấu các khu vực quan trọng:
  - Overview WIP: Số lượng bag theo công đoạn, trạng thái
  - Bảng chi tiết: Danh sách bag/PO trễ theo từng công đoạn, xưởng, tổ

**Slide 3: Use case minh họa**
- **Scenario**: "Mỗi sáng, trưởng xưởng cần biết hôm nay cần ưu tiên xử lý bag nào"
- **Các bước**:
  1. Xem tổng quan WIP: Số lượng bag theo công đoạn, trạng thái
  2. Lọc theo xưởng/tổ của mình
  3. Xem danh sách bag/PO trễ cần ưu tiên
  4. Xác định công đoạn nào cần tập trung xử lý

**Thông điệp**: Dashboard này là bảng điều khiển vận hành hàng ngày cho xưởng/tổ.

**Speaker notes**:
- "Dashboard Tiến độ sản xuất là công cụ vận hành hàng ngày. Mỗi sáng, trưởng xưởng có thể mở dashboard này để xem: Hôm nay có bao nhiêu bag đang ở công đoạn của mình? Bag nào đang bị trễ cần ưu tiên? Công đoạn nào đang có nhiều hàng chờ xử lý?..."
- Dành 3-5 phút cho câu hỏi mở: "Anh/chị có muốn mình cùng xem tình trạng WIP của xưởng/tổ mình không?"

#### 135'-150' - Thống nhất cách sử dụng báo cáo BI

**Slide 1: Định nghĩa chung các KPI chính**

Trình bày định nghĩa ngắn gọn cho các KPI chính:
- **Tỷ lệ đáp ứng đơn hàng**: Số lượng đã packing/invoice / Số lượng kế hoạch
- **Tỷ lệ hoàn thành KHSX**: Số lượng thực tế / Số lượng kế hoạch
- **Leadtime**: Thời gian từ mốc A đến mốc B (ví dụ: từ SO đến Packing)
- **WIP**: Số lượng bag đang trong quá trình sản xuất (chưa packing)

**Slide 2: Nguyên tắc filter**

- Filter theo thời gian: Chọn kỳ phân tích (tháng, tuần, ngày)
- Filter theo xưởng/tổ: Xem kết quả của đơn vị mình
- Filter theo khách hàng/PO: Xem chi tiết một đơn hàng cụ thể
- **Lưu ý**: Tránh kết hợp nhiều filter cùng lúc có thể gây hiểu nhầm

**Slide 3: Quy trình yêu cầu thay đổi**

- Nếu thấy số liệu bất hợp lý hoặc thiếu:
  1. Ghi lại vấn đề cụ thể (số liệu nào, ở dashboard nào, thời điểm nào)
  2. Liên hệ team DA qua [channel/template]
  3. Team DA sẽ kiểm tra và phản hồi trong [thời gian]

**Slide 4: Lưu ý quan trọng**

- Tất cả số liệu trong bộ báo cáo đều từ cùng một nguồn dữ liệu chuẩn hóa, đảm bảo nhất quán
- Dữ liệu được cập nhật hàng ngày
- Nếu có thắc mắc về số liệu, vui lòng liên hệ team DA

**Speaker notes**:
- "Để đảm bảo mọi người sử dụng bộ báo cáo hiệu quả, mình muốn thống nhất một số nguyên tắc: Định nghĩa các KPI, cách sử dụng filter, và quy trình yêu cầu thay đổi. Mình sẽ trình bày ngắn gọn..."

#### 150'-180' - Hỏi đáp, tổng kết & bước tiếp theo

**Thu thập feedback nhanh**:
- Câu hỏi: "Dashboard nào anh/chị nghĩ sẽ dùng nhiều nhất hàng ngày?"
- Câu hỏi: "Điểm thiếu lớn nhất hiện tại là gì?"
- Câu hỏi: "Có câu hỏi nghiệp vụ nào mà bộ báo cáo chưa trả lời được không?"

**Tổng kết lại 3-5 ý chính**:
1. Bộ báo cáo trả lời được các câu hỏi I & II về Kế hoạch sản xuất và đáp ứng đơn hàng
2. Mỗi dashboard có vai trò riêng trong câu chuyện quản trị
3. Tất cả dashboard dùng chung nguồn dữ liệu, đảm bảo nhất quán
4. Cách yêu cầu cải tiến và mở rộng

**Đề xuất bước tiếp theo**:
- Run pilot với 1-2 xưởng/tổ trong 2-4 tuần
- Ghi nhận thêm yêu cầu từ người dùng
- Điều chỉnh KPI/visual dựa trên feedback
- Mở rộng cho toàn bộ khối sản xuất sau khi pilot thành công

**Speaker notes**:
- "Cảm ơn anh/chị đã dành thời gian tham dự buổi trình bày. Mình rất mong nhận được phản hồi và góp ý từ anh/chị. Bước tiếp theo, mình đề xuất chạy thử với 1-2 xưởng/tổ trong 2-4 tuần để thu thập thêm feedback trước khi mở rộng cho toàn bộ khối sản xuất..."

---

## Kịch bản trình bày chi tiết

### Mở đầu

**Câu mở đầu gợi ý**:
"Chào mừng anh/chị đến với buổi trình bày về bộ báo cáo BI Kế hoạch sản xuất. Như anh/chị đã biết, hiện tại chúng ta gặp khó khăn trong việc trả lời nhanh các câu hỏi về tỷ lệ đáp ứng đơn hàng, leadtime, và tình trạng hoàn thành kế hoạch sản xuất. Bộ báo cáo KHSX mới được xây dựng để giải quyết những vấn đề này."

**Chuyển cảnh sang phần Bối cảnh**:
"Trước khi đi vào chi tiết từng dashboard, mình muốn nhắc lại bối cảnh và mục đích của bộ báo cáo..."

### Chuyển cảnh giữa các phần

**Từ Bối cảnh → Giới thiệu Dashboard**:
"Với những mục tiêu và câu hỏi nghiệp vụ đã nêu, team DA đã xây dựng 4 dashboard tương ứng. Mình sẽ giới thiệu tổng quan trước, sau đó đi vào chi tiết từng dashboard..."

**Từ Giới thiệu Dashboard → Walkthrough**:
"Bây giờ mình sẽ đi vào chi tiết từng dashboard. Mình sẽ trình bày theo thứ tự: Kế hoạch sản xuất → Tỷ lệ đáp ứng → Leadtime → Tiến độ sản xuất, tạo thành một câu chuyện quản trị hoàn chỉnh..."

**Từ Dashboard 1 → Dashboard 2**:
"Sau khi đã nắm được tình trạng hoàn thành kế hoạch, câu hỏi tiếp theo là: Chúng ta đáp ứng đơn hàng cho Kinh doanh đến mức nào? Dashboard Tỷ lệ đáp ứng sẽ trả lời câu hỏi này..."

**Từ Dashboard 2 → Dashboard 3**:
"Khi biết được tỷ lệ đáp ứng, câu hỏi tiếp theo là: Tại sao một số đơn hàng lại bị trễ? Thời gian từ SO đến Packing/Invoice là bao lâu? Dashboard Leadtime sẽ giúp chúng ta phân tích..."

**Từ Dashboard 3 → Dashboard 4**:
"Cuối cùng, để quản lý vận hành hàng ngày, chúng ta cần biết: Hiện giờ bag đang nằm ở đâu trong quy trình? Dashboard Tiến độ sản xuất là công cụ cho việc này..."

**Từ Walkthrough → Thống nhất nguyên tắc**:
"Sau khi đã xem qua 4 dashboard, mình muốn thống nhất một số nguyên tắc để đảm bảo mọi người sử dụng bộ báo cáo hiệu quả..."

**Từ Thống nhất nguyên tắc → Hỏi đáp**:
"Bây giờ mình rất mong nhận được phản hồi và câu hỏi từ anh/chị..."

### Câu hỏi gợi mở trong từng phần

**Trong phần Walkthrough Dashboard 1**:
- "Anh/chị có case thực tế nào về tình trạng hoàn thành kế hoạch mà muốn mình cùng xem trên dashboard không?"
- "Xưởng/tổ của anh/chị thường gặp khó khăn gì trong việc hoàn thành kế hoạch?"

**Trong phần Walkthrough Dashboard 2**:
- "Anh/chị có khách hàng nào muốn mình cùng xem tình trạng đáp ứng không?"
- "Anh/chị thường trao đổi với Kinh doanh về đơn hàng như thế nào?"

**Trong phần Walkthrough Dashboard 3**:
- "Anh/chị có nhóm đơn hàng nào đang bị trễ mà muốn mình cùng phân tích leadtime không?"
- "Công đoạn nào anh/chị nghĩ thường là bottleneck?"

**Trong phần Walkthrough Dashboard 4**:
- "Anh/chị có muốn mình cùng xem tình trạng WIP của xưởng/tổ mình không?"
- "Mỗi sáng, anh/chị thường cần thông tin gì để quản lý vận hành?"

**Trong phần Hỏi đáp**:
- "Dashboard nào anh/chị nghĩ sẽ dùng nhiều nhất hàng ngày?"
- "Điểm thiếu lớn nhất hiện tại là gì?"
- "Có câu hỏi nghiệp vụ nào mà bộ báo cáo chưa trả lời được không?"

### Điểm cần nhấn mạnh

1. **Tính nhất quán của dữ liệu**: Tất cả dashboard dùng chung nguồn dữ liệu, đảm bảo số liệu thống nhất
2. **Vai trò riêng của từng dashboard**: Mỗi dashboard trả lời một nhóm câu hỏi cụ thể, tránh dùng sai mục đích
3. **Tính thực tế**: Bộ báo cáo được xây dựng dựa trên câu hỏi nghiệp vụ thực tế từ Giám đốc khối sản xuất và phòng Kế hoạch
4. **Tính mở rộng**: Bộ báo cáo có thể được mở rộng và cải tiến dựa trên feedback từ người dùng

---

## Nguyên tắc thống nhất khi sử dụng báo cáo BI

### Định nghĩa các KPI chính

#### Tỷ lệ đáp ứng đơn hàng
- **Công thức**: (Số lượng đã packing/invoice / Số lượng kế hoạch) × 100%
- **Ý nghĩa**: Phần trăm đơn hàng đã được hoàn thành so với kế hoạch
- **Đơn vị**: %

#### Tỷ lệ hoàn thành KHSX
- **Công thức**: (Số lượng thực tế / Số lượng kế hoạch) × 100%
- **Ý nghĩa**: Phần trăm kế hoạch sản xuất đã được hoàn thành
- **Đơn vị**: %

#### Leadtime
- **Định nghĩa**: Thời gian từ mốc A đến mốc B (ví dụ: từ SO đến Packing)
- **Đơn vị**: Ngày
- **Các loại leadtime**:
  - Leadtime tổng: Từ SO đến Packing/Invoice
  - Leadtime từng công đoạn: Từng bước trong quy trình sản xuất

#### WIP (Work In Process)
- **Định nghĩa**: Số lượng bag đang trong quá trình sản xuất (chưa packing)
- **Đơn vị**: Số lượng bag
- **Phân loại**: Theo công đoạn, xưởng, tổ

### Nguyên tắc filter

#### Filter theo thời gian
- **Mục đích**: Xem kết quả trong một khoảng thời gian cụ thể
- **Cách sử dụng**: Chọn kỳ phân tích (tháng, tuần, ngày) từ slicer
- **Lưu ý**: Đảm bảo chọn cùng một kỳ khi so sánh giữa các dashboard

#### Filter theo xưởng/tổ
- **Mục đích**: Xem kết quả của đơn vị mình
- **Cách sử dụng**: Chọn xưởng/tổ từ slicer
- **Lưu ý**: Có thể chọn nhiều xưởng/tổ để so sánh

#### Filter theo khách hàng/PO
- **Mục đích**: Xem chi tiết một đơn hàng cụ thể
- **Cách sử dụng**: Chọn khách hàng/PO từ slicer hoặc tìm kiếm
- **Lưu ý**: Khi filter theo PO, có thể drill-down đến bag level

#### Lưu ý chung
- **Tránh kết hợp nhiều filter cùng lúc** có thể gây hiểu nhầm
- **Reset filter** trước khi bắt đầu phân tích mới
- **Lưu filter** nếu cần xem lại sau

### Quy trình yêu cầu thay đổi

#### Khi phát hiện số liệu bất hợp lý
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

#### Khi cần thêm chỉ số/visual mới
1. **Mô tả yêu cầu**:
   - Chỉ số/visual cần thêm là gì?
   - Mục đích sử dụng?
   - Dashboard nào cần thêm?

2. **Liên hệ team DA**:
   - Qua email: [email]
   - Qua channel: [channel]
   - Template: [template]

3. **Team DA sẽ**:
   - Đánh giá tính khả thi
   - Ước tính thời gian thực hiện
   - Phản hồi và lên kế hoạch triển khai

### Lưu ý quan trọng

1. **Tính nhất quán của dữ liệu**:
   - Tất cả số liệu trong bộ báo cáo đều từ cùng một nguồn dữ liệu chuẩn hóa
   - Đảm bảo số liệu thống nhất giữa các dashboard
   - Nếu có thắc mắc về số liệu, vui lòng liên hệ team DA

2. **Tần suất cập nhật**:
   - Dữ liệu được cập nhật hàng ngày
   - Thời gian cập nhật: [thời gian]
   - Nếu cần dữ liệu real-time, vui lòng liên hệ team DA

3. **Quyền truy cập**:
   - Mỗi người dùng có quyền truy cập phù hợp với vai trò
   - Nếu cần thay đổi quyền truy cập, vui lòng liên hệ team DA

---

## Phụ lục - Mapping câu hỏi nghiệp vụ với Dashboard

### Bảng mapping tổng quan

| Câu hỏi | Dashboard chính | KPI/Chỉ số chính |
|---------|-----------------|------------------|
| **Nhóm I: Sản lượng đơn hàng và chỉ số đáp ứng đơn hàng** |
| 1. Sản lượng ĐH theo KH của KD | Dashboard 2: Tỷ lệ đáp ứng | Sản lượng kế hoạch |
| 2. Sản lượng ĐH đã nhận được của KD | Dashboard 2: Tỷ lệ đáp ứng | Sản lượng thực tế |
| 3. Tỷ lệ đáp ứng ĐH cho kinh doanh | Dashboard 2: Tỷ lệ đáp ứng | Tỷ lệ đáp ứng đơn hàng |
| 4. Tỷ lệ đáp ứng ĐH của từng xưởng | Dashboard 2: Tỷ lệ đáp ứng | Tỷ lệ đáp ứng theo xưởng |
| 5. Tỷ lệ đáp ứng ĐH của từng tổ | Dashboard 2: Tỷ lệ đáp ứng | Tỷ lệ đáp ứng theo tổ |
| 6. Leadtime sản xuất và giao hàng từ lúc nhận SO - Packing | Dashboard 3: Leadtime | Leadtime tổng (SO → Packing) |
| 7. Số lượng invoice | Dashboard 2: Tỷ lệ đáp ứng | Số lượng invoice |
| 8. Số lượng sản xuất packing | Dashboard 2: Tỷ lệ đáp ứng | Số lượng packing |
| 9. Nguyên nhân không đáp ứng ĐH của từng xưởng và từng tổ | Dashboard 2: Tỷ lệ đáp ứng<br>Dashboard 4: Tiến độ sản xuất | Trạng thái bag/PO, công đoạn trễ |
| 10. Chi tiết các PO và khách hàng bị trễ ĐH | Dashboard 2: Tỷ lệ đáp ứng<br>Dashboard 4: Tiến độ sản xuất | Danh sách PO/bag trễ |
| **Nhóm II: Kế hoạch sản xuất** |
| 1. Tỷ lệ hoàn thành KHSX | Dashboard 1: Kế hoạch sản xuất mới | Tỷ lệ hoàn thành KHSX |
| 2. Tỷ lệ hoàn thành KHSX của từng xưởng | Dashboard 1: Kế hoạch sản xuất mới | Tỷ lệ hoàn thành KHSX theo xưởng |
| 3. Tỷ lệ hoàn thành KHSX của từng tổ | Dashboard 1: Kế hoạch sản xuất mới | Tỷ lệ hoàn thành KHSX theo tổ |
| 4. Phân tích tỷ lệ và số lượng hàng không hoàn thành KHSX của xưởng | Dashboard 1: Kế hoạch sản xuất mới<br>Dashboard 4: Tiến độ sản xuất | Số lượng hàng không hoàn thành theo xưởng |
| 5. Phân tích tỷ lệ và số lượng hàng không hoàn thành KHSX của tổ | Dashboard 1: Kế hoạch sản xuất mới<br>Dashboard 4: Tiến độ sản xuất | Số lượng hàng không hoàn thành theo tổ |
| 6. Phân tích tỷ lệ và số lượng hàng không hoàn thành KHSX của cá nhân | Dashboard 1: Kế hoạch sản xuất mới | Số lượng hàng không hoàn thành theo cá nhân |
| 7. Chi tiết các Bag, PO hàng bị trễ trong từng công đoạn | Dashboard 4: Tiến độ sản xuất | Danh sách bag/PO trễ theo công đoạn |
| 8. Số lượng packing theo tháng nhận đơn | Dashboard 1: Kế hoạch sản xuất mới | Số lượng packing theo tháng |
| 9. Số lượng hàng nằm trong từng công đoạn | Dashboard 4: Tiến độ sản xuất | WIP theo công đoạn |
| 10. Thời gian đồng bộ finding và thời gian In Out khâu Finding | Dashboard 3: Leadtime<br>Dashboard 4: Tiến độ sản xuất | Leadtime Finding, trạng thái sync Finding |

### Chi tiết mapping theo Dashboard

#### Dashboard 1: Kế hoạch sản xuất mới

**Câu hỏi trả lời được**:
- Tỷ lệ hoàn thành KHSX (toàn khối, xưởng, tổ, cá nhân)
- Số lượng packing theo tháng nhận đơn
- Số lượng hàng không hoàn thành KHSX

**KPI/Chỉ số chính**:
- Tỷ lệ hoàn thành KHSX (%)
- Số lượng kế hoạch vs thực tế
- Số lượng packing theo tháng
- Số lượng hàng không hoàn thành

**Cách sử dụng**:
- Filter theo thời gian (tháng, tuần)
- Filter theo xưởng/tổ/cá nhân
- Drill-down từ tổng khối → xưởng → tổ → cá nhân → bag/PO

#### Dashboard 2: Tỷ lệ đáp ứng

**Câu hỏi trả lời được**:
- Sản lượng ĐH theo KH, sản lượng ĐH đã nhận
- Tỷ lệ đáp ứng cho Kinh doanh, theo xưởng/tổ
- Số lượng Invoice/Packing
- Nguyên nhân không đáp ứng
- Chi tiết các PO và khách hàng bị trễ

**KPI/Chỉ số chính**:
- Tỷ lệ đáp ứng đơn hàng (%)
- Sản lượng kế hoạch vs thực tế
- Số lượng Invoice/Packing
- Top khách hàng/PO bị trễ
- Nguyên nhân trễ (theo trạng thái, công đoạn)

**Cách sử dụng**:
- Filter theo thời gian (tháng, tuần)
- Filter theo khách hàng/PO
- Filter theo xưởng/tổ
- Xem chi tiết PO/bag trễ

#### Dashboard 3: Leadtime

**Câu hỏi trả lời được**:
- Leadtime sản xuất và giao hàng từ SO đến Packing/Invoice
- Leadtime từng công đoạn
- Thời gian đồng bộ finding và thời gian In Out khâu Finding

**KPI/Chỉ số chính**:
- Leadtime tổng (SO → Packing/Invoice)
- Leadtime từng công đoạn (Finding, Casting, Packing, Invoice)
- Phân bố leadtime theo xưởng/tổ/công đoạn
- Công đoạn bottleneck

**Cách sử dụng**:
- Filter theo thời gian (tháng, tuần)
- Filter theo xưởng/tổ/công đoạn
- Xem phân bố leadtime và xác định bottleneck

#### Dashboard 4: Tiến độ sản xuất

**Câu hỏi trả lời được**:
- Số lượng bag đang nằm ở từng công đoạn
- Trạng thái sync Finding/Casting/Packing
- WIP theo xưởng/tổ
- Chi tiết các Bag, PO hàng bị trễ trong từng công đoạn
- Nguyên nhân không đáp ứng

**KPI/Chỉ số chính**:
- WIP theo công đoạn (số lượng bag)
- Trạng thái bag (đã sync finding, đã đúc, đã packing...)
- Danh sách bag/PO trễ theo công đoạn, xưởng, tổ
- Thời gian đồng bộ finding

**Cách sử dụng**:
- Filter theo thời gian (ngày, tuần)
- Filter theo xưởng/tổ/công đoạn
- Xem danh sách bag/PO trễ cần ưu tiên

---

## Hướng dẫn chuẩn bị Slide Deck

### Tổng quan

Slide deck nên được chuẩn bị với khoảng **25-30 slides**, tập trung vào giá trị nghiệp vụ và cách sử dụng dashboard. Tránh các slide kỹ thuật chi tiết về kiến trúc dữ liệu.

### Danh sách slide đề xuất

#### Phần mở đầu (5 slides)

**Slide 1: Title Slide**
- Tiêu đề: "Bộ báo cáo BI Kế hoạch sản xuất (KHSX)"
- Phụ đề: "Giới thiệu và hướng dẫn sử dụng"
- Ngày trình bày, người trình bày

**Slide 2: Agenda**
- Check-in & Ice-breaker (10 phút)
- Bối cảnh, mục đích, ý nghĩa & phạm vi (20 phút)
- Giới thiệu bộ báo cáo KHSX (15 phút)
- Walkthrough 4 dashboard (90-100 phút)
- Thống nhất cách sử dụng (15 phút)
- Hỏi đáp & Tổng kết (20-30 phút)

**Slide 3: Bối cảnh vận hành**
- Sơ đồ: SO → PO → Sản xuất → Packing → Invoice
- Vai trò của từng bộ phận
- **Speaker note**: "Trước khi đi vào chi tiết, mình muốn nhắc lại bối cảnh vận hành của doanh nghiệp..."

**Slide 4: Vấn đề hiện tại**
- Liệt kê các pain points:
  - Khó trả lời nhanh về tỷ lệ đáp ứng đơn hàng
  - Khó theo dõi leadtime
  - Khó xác định nguyên nhân trễ
  - Khó đánh giá hoàn thành kế hoạch
- **Speaker note**: "Những vấn đề này đã được Giám đốc khối sản xuất và phòng Kế hoạch xác định..."

**Slide 5: Câu hỏi nghiệp vụ trọng tâm**
- Nhóm I: Sản lượng đơn hàng và chỉ số đáp ứng (10 câu hỏi)
- Nhóm II: Kế hoạch sản xuất (10 câu hỏi)
- **Speaker note**: "Bộ báo cáo KHSX được xây dựng để trả lời 20 câu hỏi này..."

#### Phần giới thiệu (3 slides)

**Slide 6: Mục đích & ý nghĩa**
- **Với Giám đốc khối sản xuất**: Nhìn toàn cảnh, ra quyết định nhanh
- **Với phòng Kế hoạch**: Chủ động điều phối kế hoạch & năng lực
- **Với Xưởng/Tổ/Cá nhân**: Biết rõ KPI và tình trạng hiện tại

**Slide 7: Lưu ý về dữ liệu**
- Dữ liệu được lấy từ hệ thống sản xuất, chuẩn hóa và nhất quán
- Tất cả dashboard dùng chung nguồn dữ liệu
- Dữ liệu được cập nhật hàng ngày
- **Speaker note**: "Điểm quan trọng: Tất cả dashboard dùng chung nguồn dữ liệu, đảm bảo số liệu nhất quán..."

**Slide 8: Tổng quan 4 Dashboard - Bản đồ quản trị KHSX**
- Sơ đồ 4 dashboard với mũi tên kết nối:
  1. Kế hoạch sản xuất mới → "KHSX được xây như thế nào?"
  2. Tỷ lệ đáp ứng → "Đáp ứng đơn hàng đến mức nào?"
  3. Leadtime → "Thời gian sản xuất ra sao?"
  4. Tiến độ sản xuất → "Bag đang ở đâu?"
- **Speaker note**: "4 dashboard tạo thành một câu chuyện quản trị hoàn chỉnh..."

#### Phần Dashboard 1: Kế hoạch sản xuất mới (4 slides)

**Slide 9: Dashboard 1 - Mục tiêu & câu hỏi chính**
- Mục tiêu: Trả lời "KHSX được xây như thế nào? Tỷ lệ hoàn thành ra sao?"
- Câu hỏi chính:
  - Tỷ lệ hoàn thành KHSX (toàn khối, xưởng, tổ, cá nhân)
  - Số lượng packing theo tháng nhận đơn
  - Số lượng hàng không hoàn thành KHSX

**Slide 10: Dashboard 1 - Screenshot tổng quan**
- Screenshot dashboard với các khu vực được đánh dấu:
  - KPI chính: Tỷ lệ hoàn thành KHSX
  - Chart plan vs actual
  - Bảng chi tiết theo xưởng/tổ
- **Speaker note**: "Đây là giao diện tổng quan của dashboard. Mình sẽ chỉ các khu vực quan trọng..."

**Slide 11: Dashboard 1 - Use case minh họa**
- **Scenario**: "Họp kế hoạch tháng, cần đánh giá tình trạng hoàn thành KHSX"
- **Các bước**:
  1. Xem tổng quan tỷ lệ hoàn thành toàn khối
  2. Drill-down từ tổng khối → xưởng → tổ → cá nhân
  3. Chọn tháng cụ thể, xem xưởng/tổ nào không hoàn thành
  4. Link sang chi tiết bag/PO
- **Speaker note**: "Mình sẽ minh họa bằng một use case thực tế..."

**Slide 12: Dashboard 1 - Thông điệp**
- Dashboard này dùng để họp kế hoạch định kỳ (tuần/tháng)
- Rà soát khoảng cách giữa kế hoạch và thực tế
- **Speaker note**: "Dashboard này là công cụ cho các cuộc họp kế hoạch định kỳ..."

#### Phần Dashboard 2: Tỷ lệ đáp ứng (4 slides)

**Slide 13: Dashboard 2 - Mục tiêu & câu hỏi chính**
- Mục tiêu: Trả lời "Đáp ứng đơn hàng cho Kinh doanh đến mức nào?"
- Câu hỏi chính:
  - Sản lượng ĐH theo KH, sản lượng ĐH đã nhận
  - Tỷ lệ đáp ứng cho Kinh doanh, theo xưởng/tổ
  - Nguyên nhân không đáp ứng
  - Chi tiết các PO và khách hàng bị trễ

**Slide 14: Dashboard 2 - Screenshot tổng quan**
- Screenshot dashboard với các khu vực được đánh dấu:
  - KPI tổng: Tỷ lệ đáp ứng đơn hàng
  - Bảng/Matrix: Tỷ lệ đáp ứng theo xưởng, tổ, cá nhân
  - Top khách hàng/PO bị trễ

**Slide 15: Dashboard 2 - Use case minh họa**
- **Scenario**: "Kinh doanh hỏi về tình trạng đơn hàng của khách hàng quan trọng"
- **Các bước**:
  1. Xem tổng quan tỷ lệ đáp ứng theo kỳ
  2. Lọc theo khách hàng quan trọng
  3. Xem tỷ lệ đáp ứng và danh sách PO trễ
  4. Phân tích nguyên nhân trễ

**Slide 16: Dashboard 2 - Thông điệp**
- Dashboard này là ngôn ngữ chung giữa Khối sản xuất và Kinh doanh
- Trao đổi về đơn hàng đáp ứng/không đáp ứng

#### Phần Dashboard 3: Leadtime (4 slides)

**Slide 17: Dashboard 3 - Mục tiêu & câu hỏi chính**
- Mục tiêu: Trả lời "Thời gian từ SO đến Packing/Invoice ra sao? Khâu nào kéo dài?"
- Câu hỏi chính:
  - Leadtime sản xuất và giao hàng từ SO đến Packing/Invoice
  - Leadtime từng công đoạn
  - Công đoạn nào đang là bottleneck

**Slide 18: Dashboard 3 - Screenshot tổng quan**
- Screenshot dashboard với các khu vực được đánh dấu:
  - Biểu đồ phân bố leadtime theo xưởng/tổ/công đoạn
  - Highlight công đoạn có leadtime bất thường
  - Bảng chi tiết leadtime theo bag/PO

**Slide 19: Dashboard 3 - Use case minh họa**
- **Scenario**: "Tìm hiểu vì sao một nhóm đơn hàng bị trễ"
- **Các bước**:
  1. Xem tổng quan leadtime theo công đoạn
  2. Xác định công đoạn có leadtime bất thường
  3. Drill-down vào công đoạn đó
  4. Phân tích nguyên nhân và đề xuất giải pháp

**Slide 20: Dashboard 3 - Thông điệp**
- Dashboard này dùng để phát hiện bottleneck quy trình
- Không chỉ xem tổng leadtime, mà còn phân tích từng công đoạn

#### Phần Dashboard 4: Tiến độ sản xuất (4 slides)

**Slide 21: Dashboard 4 - Mục tiêu & câu hỏi chính**
- Mục tiêu: Trả lời "Hiện giờ bag đang nằm ở đâu trong quy trình? WIP thế nào?"
- Câu hỏi chính:
  - Số lượng bag đang nằm ở từng công đoạn
  - Trạng thái sync Finding/Casting/Packing
  - Chi tiết các Bag, PO hàng bị trễ

**Slide 22: Dashboard 4 - Screenshot tổng quan**
- Screenshot dashboard với các khu vực được đánh dấu:
  - Overview WIP: Số lượng bag theo công đoạn, trạng thái
  - Bảng chi tiết: Danh sách bag/PO trễ theo công đoạn, xưởng, tổ

**Slide 23: Dashboard 4 - Use case minh họa**
- **Scenario**: "Mỗi sáng, trưởng xưởng cần biết hôm nay cần ưu tiên xử lý bag nào"
- **Các bước**:
  1. Xem tổng quan WIP: Số lượng bag theo công đoạn, trạng thái
  2. Lọc theo xưởng/tổ của mình
  3. Xem danh sách bag/PO trễ cần ưu tiên
  4. Xác định công đoạn nào cần tập trung xử lý

**Slide 24: Dashboard 4 - Thông điệp**
- Dashboard này là bảng điều khiển vận hành hàng ngày cho xưởng/tổ
- Công cụ quản lý WIP và ưu tiên xử lý

#### Phần thống nhất nguyên tắc (3 slides)

**Slide 25: Định nghĩa các KPI chính**
- Tỷ lệ đáp ứng đơn hàng: (Số lượng đã packing/invoice / Số lượng kế hoạch) × 100%
- Tỷ lệ hoàn thành KHSX: (Số lượng thực tế / Số lượng kế hoạch) × 100%
- Leadtime: Thời gian từ mốc A đến mốc B
- WIP: Số lượng bag đang trong quá trình sản xuất

**Slide 26: Nguyên tắc filter**
- Filter theo thời gian: Chọn kỳ phân tích (tháng, tuần, ngày)
- Filter theo xưởng/tổ: Xem kết quả của đơn vị mình
- Filter theo khách hàng/PO: Xem chi tiết một đơn hàng cụ thể
- **Lưu ý**: Tránh kết hợp nhiều filter cùng lúc có thể gây hiểu nhầm

**Slide 27: Quy trình yêu cầu thay đổi**
- Nếu thấy số liệu bất hợp lý hoặc thiếu:
  1. Ghi lại vấn đề cụ thể
  2. Liên hệ team DA qua [channel/template]
  3. Team DA sẽ kiểm tra và phản hồi

#### Phần kết thúc (2 slides)

**Slide 28: Tổng kết**
- Bộ báo cáo trả lời được các câu hỏi I & II về Kế hoạch sản xuất và đáp ứng đơn hàng
- Mỗi dashboard có vai trò riêng trong câu chuyện quản trị
- Tất cả dashboard dùng chung nguồn dữ liệu, đảm bảo nhất quán
- Cách yêu cầu cải tiến và mở rộng

**Slide 29: Bước tiếp theo**
- Run pilot với 1-2 xưởng/tổ trong 2-4 tuần
- Ghi nhận thêm yêu cầu từ người dùng
- Điều chỉnh KPI/visual dựa trên feedback
- Mở rộng cho toàn bộ khối sản xuất sau khi pilot thành công

**Slide 30: Q&A & Cảm ơn**
- Câu hỏi và thảo luận
- Cảm ơn mọi người đã tham dự
- Thông tin liên hệ team DA

### Gợi ý về Visual Design

1. **Màu sắc**: Sử dụng màu sắc nhất quán, tránh quá nhiều màu gây rối
2. **Font chữ**: Font rõ ràng, dễ đọc, kích thước đủ lớn (tối thiểu 18pt cho body text)
3. **Screenshot dashboard**: 
   - Chụp screenshot ở độ phân giải cao
   - Đánh dấu các khu vực quan trọng bằng mũi tên hoặc highlight
   - Thêm chú thích ngắn gọn
4. **Sơ đồ**: Sử dụng sơ đồ đơn giản, dễ hiểu, tránh quá phức tạp
5. **Consistency**: Giữ nhất quán về layout, màu sắc, font chữ trong toàn bộ slide deck

### Checklist trước khi trình bày

- [ ] Đã chuẩn bị đủ slide theo danh sách
- [ ] Đã thêm speaker notes cho từng slide
- [ ] Đã chụp screenshot các dashboard với chất lượng tốt
- [ ] Đã kiểm tra các link và drill-down trong dashboard hoạt động
- [ ] Đã chuẩn bị use case minh họa cụ thể
- [ ] Đã test trình bày với thời gian thực tế
- [ ] Đã chuẩn bị câu trả lời cho các câu hỏi thường gặp
- [ ] Đã chuẩn bị backup plan nếu có vấn đề kỹ thuật

---

## Tổng kết

Bộ báo cáo BI Kế hoạch sản xuất (KHSX) được xây dựng để trả lời các câu hỏi nghiệp vụ quan trọng về kế hoạch sản xuất và đáp ứng đơn hàng. Bộ báo cáo gồm 4 dashboard, mỗi dashboard có vai trò riêng trong câu chuyện quản trị:

1. **Kế hoạch sản xuất mới**: Đánh giá tình trạng hoàn thành kế hoạch
2. **Tỷ lệ đáp ứng**: Đo mức độ đáp ứng đơn hàng cho Kinh doanh
3. **Leadtime**: Phân tích thời gian sản xuất và phát hiện bottleneck
4. **Tiến độ sản xuất**: Quản lý vận hành hàng ngày và WIP

Tất cả dashboard dùng chung nguồn dữ liệu chuẩn hóa, đảm bảo tính nhất quán. Bộ báo cáo có thể được mở rộng và cải tiến dựa trên feedback từ người dùng.

---

**Tài liệu này được cập nhật lần cuối**: [Ngày]
**Phiên bản**: 1.0
**Người soạn**: Team DA
