## Hướng dẫn sử dụng DAG UI Config

### 1. Mục tiêu & ý nghĩa

DAG UI Config là một ứng dụng Flask giúp bạn (vị trí **DA / BI developer**) cấu hình và sinh **pipeline DAG chuẩn trên Airflow** cho các dashboard Power BI, với các bước đầy đủ:

- **Trigger Airbyte Connection Sync**: tải dữ liệu raw mới về DWH.
- **Chạy dbt run**: transform & làm mới các mô hình data mart.
- **Trigger Power BI Dataset Refresh**: giúp dashboard Power BI lấy dữ liệu mới sau transform.
- **Audit log + Thông báo Telegram**: theo dõi lịch sử chạy pipeline & nhận cảnh báo.

Thay vì phải:
- Mở nhiều file Python/YAML (`flow_*.py`, `*_config.py`, `schema.yml`, `sources_*.yml`)
- Nhớ và gõ tay `connection_id`, danh sách dbt models, `dag_id`, `schedule_interval`…

…bạn chỉ cần thao tác trên **một UI duy nhất**, có auto-detect dựa trên **dbt meta.dashboard trong `dbt_project/models/marts/schema.yml`** và metadata từ Airbyte/Power BI.

---

### 2. Cách chạy dự án & mở DAG UI Config

- **Backend / Airflow + DWH**: đã được chạy trong Docker / môi trường của bạn.
- **DAG UI Config (Flask app)**:
  - Chạy trên host (hoặc container) với lệnh (ví dụ):
    ```bash
    cd /home/devops/e2e-data-platform
    export FLASK_APP=dashboard_config_app:create_app
    flask run --host=0.0.0.0 --port=5000
    ```
  - Mở trình duyệt: `http://<host>:5000`
  - Đăng nhập bằng credentials được cấu hình trong env vars:
    - **Username**: `$DASHBOARD_AUTH_USERNAME`
    - **Password**: `$DASHBOARD_AUTH_PASSWORD`

Sau khi login, bạn sẽ thấy menu chính:
- Dashboards
- Tạo Pipeline DAG (wizard)
- Airbyte Streams
- Generate `airbyte_common.py`
- Generate `sources_airbyte.yml`
- Audit Tasks
- Airbyte Sync
- Logs
- Manage dbt Models

---

### 3. Các tính năng chính

#### 3.1. Quản lý Dashboard Config

- **Mục đích**: Tạo & chỉnh sửa cấu hình cho từng dashboard (theo `dashboard.code`).
- **Config chính**:
  - `code`, `name`, `dag_id`, `schedule_interval`
  - Power BI: `workspace_id`, `dataset_id`
  - Chế độ:
    - `dbt_mode`: auto / manual / mixed
    - `airbyte_mode`: auto / manual / mixed

- **Dữ liệu lưu trong DB**:
  - `dashboard_config`
  - `dashboard_airbyte_connections`
  - `dashboard_dbt_models`
  - `airbyte_sync_policy`

#### 3.2. Auto-fill Airbyte connections & dbt models

- **Dựa trên**:
  - `meta.dashboard` trong `dbt_project/models/marts/schema.yml`
  - `sources_airbyte.yml` + `airbyte_common.py` (mapping stream → `airbyte_connection_key` → `connection_id`)
- **Cách hoạt động**:
  - Khi bạn chọn `dbt_mode = auto` và/hoặc `airbyte_mode = auto` và bấm **“Lưu thông tin chung”**:
    - App sẽ đọc `manifest.json` của dbt & `schema.yml`
    - Tìm tất cả models có `meta.dashboard` chứa `dashboard_code`
    - Truy vết upstream để lấy đủ models cần chạy
    - Từ các models này, truy vết sources → `meta.airbyte_connection_key` → `airbyte_common.AIRBYTE_CONNECTIONS` → `connection_id`
    - Ghi vào:
      - `dashboard_dbt_models`
      - `dashboard_airbyte_connections`

#### 3.3. Generate / Import Python config file (`*_config.py`)

- **Generate config**:
  - Từ dashboard detail → nút **“Generate Python config”**
  - Sinh file `src/config/<code>_config.py` với:
    - `DBT_MODELS_<CODE>`
    - `AIRBYTE_CONNECTION_KEYS_<CODE>`
    - Các thông tin DAG, Power BI…

- **Import config**:
  - Từ dashboard detail → dropdown chọn file `*_config.py` → **“Import config”**
  - Đọc ngược file → ghi vào DB:
    - `dashboard_config`
    - `dashboard_airbyte_connections`
    - `dashboard_dbt_models`

#### 3.4. Wizard Tạo Pipeline DAG

- **Mục đích**: Hướng dẫn từng bước để tạo 1 pipeline DAG mới trong `src/dags`.
- **Các bước**:
  1. Chọn hoặc tạo mới một dashboard config.
  2. Generate prerequisites (nếu chưa có):
     - `airbyte_common.py` (từ `dbo.airbyte_ingestion_tables`)
     - `sources_airbyte.yml` (từ `dbo.airbyte_ingestion_tables`)
  3. Generate DAG file:
     - Copy template `flow_tien_do_san_xuat.py` / `flow_quality_control_v2.py`
     - Thay `DASHBOARD_CODE`, `dag_id`, `schedule_interval`…
  4. Review & hoàn tất.

#### 3.5. Airbyte Streams & Metadata Tools

- **Airbyte Streams**:
  - Tra cứu `dbo.airbyte_ingestion_tables` để tìm `stream_name`, `connection_name`, `connection_id`
  - Có nút “copy” nhanh `connection_name` / `connection_id`

- **Generate `airbyte_common.py`**:
  - Đọc `dbo.airbyte_ingestion_tables`
  - Sinh `src/dags/airbyte_common.py`:
    - `AIRBYTE_CONNECTIONS[key] = AirbyteConnection(id=connection_id, ui_name=connection_name)`

- **Generate `sources_airbyte.yml`**:
  - Đọc `dbo.airbyte_ingestion_tables`
  - Sinh `dbt_project/models/staging/sources_airbyte.yml`:
    - Mỗi stream map tới `meta.airbyte_connection_key: <connection_name>`

#### 3.6. Airbyte Sync Policy UI

- **Trang Airbyte Sync Overview**:
  - Hiển thị:
    - `connection_id`, `name`, trạng thái, `last_success_end` (từ `audit_task_execution`)
    - Form chỉnh:
      - `min_success_interval_minutes`
      - `enabled` (bật/tắt policy)
      - `is_static`: bảng ít thay đổi (thường là `file__*`)
      - `is_archived`: connection/bảng đã archive (2024, 2025…)
      - `skip_sync`: luôn skip sync

- **Bảng DB**: `dbo.airbyte_sync_policy`
  - Được dùng bởi `jobs.airbyte_sync_policy.should_run_airbyte_sync()` trong DAG:
    - Skip nếu:
      - Connection đang có job running
      - `skip_sync = true`
      - `is_archived = true`
      - Thời gian từ lần success gần nhất < `effective_min_interval`

#### 3.7. Manage dbt Models (meta.dashboard)

- **Trang “Manage dbt Models”**:
  - Liệt kê tất cả models trong `models/marts/schema.yml`
  - Cho phép gán / bỏ gán `meta.dashboard` (multi-select) cho mỗi model
- **Quick assign trong Dashboard Detail**:
  - Tab riêng để assign nhanh các models cho dashboard hiện tại

---

### 4. User story & khi nào dùng DAG UI Config

#### User story 1: Tạo pipeline mới cho dashboard Power BI

**Bối cảnh**: Bạn vừa build xong dashboard Power BI mới (ví dụ `Tiến độ sản xuất`) và muốn:
- Hàng ngày Airflow tự:
  - Sync dữ liệu raw từ hệ thống nguồn qua Airbyte
  - Chạy dbt để cập nhật các data mart
  - Refresh dataset Power BI
  - Ghi log & gửi thông báo Telegram

**Bước thao tác** (trên DAG UI Config):

1. **Chuẩn bị dbt**:
   - Đảm bảo models marts đã có `meta.dashboard: tien_do_san_xuat` trong `schema.yml`.

2. **Tạo dashboard config**:
   - Vào **Dashboards → Tạo dashboard mới**:
     - `code = tien_do_san_xuat`
     - `name = Tiến độ sản xuất`
     - `dag_id = flow_tien_do_san_xuat`
     - `schedule_interval = 0 6 * * *` (chạy mỗi sáng 6h, ví dụ)
     - Nhập Power BI `workspace_id`, `dataset_id`
     - Chọn:
       - `dbt_mode = auto`
       - `airbyte_mode = auto`
     - Bấm **“Lưu thông tin chung”** → UI sẽ auto-fill:
       - Danh sách `dbt models`
       - Danh sách Airbyte connections (key + `connection_id`)

3. **Kiểm tra & tinh chỉnh Airbyte Sync Policy**:
   - Vào **Airbyte Sync**:
     - Xem `last_success_end` cho từng connection
     - Set `min_success_interval_minutes`, và tick:
       - `Static` cho `file__*`
       - `Archived` cho các connection `...2024`, `...2025` không cần sync nữa
       - `Skip` nếu connection không muốn chạy nữa
     - Bấm **“Lưu policy”**

4. **Generate Python config (tùy chọn)**:
   - Trong dashboard detail → **“Generate Python config”**
   - Sinh `src/config/tien_do_san_xuat_config.py` để dùng trong code hoặc backup.

5. **Generate DAG pipeline**:
   - Vào **🚀 Tạo Pipeline DAG** (wizard):
     1. Chọn dashboard `Tiến độ sản xuất`.
     2. Nếu chưa có:
        - Generate `airbyte_common.py`
        - Generate `sources_airbyte.yml`
     3. Bấm tạo DAG:
        - Sinh file `src/dags/flow_tien_do_san_xuat.py` từ template chuẩn:
          - Start → Airbyte sync (với policy) → dbt run → Power BI refresh → End
          - Tất cả tasks có audit log & callback gửi Telegram.
     4. Vào Airflow UI để reload & thấy DAG mới.

6. **Kiểm thử pipeline**:
   - Trong Airflow:
     - Mở DAG `flow_tien_do_san_xuat`
     - Trigger manual lần đầu
     - Kiểm tra:
       - Airbyte tasks chạy đúng connections
       - dbt run dùng đúng models
       - Power BI dataset được refresh
       - Audit log & Telegram nhận thông báo.

---

#### User story 2: Cập nhật dashboard dùng chung nhiều models

**Bối cảnh**: Một số marts (`dim_bag`, `khsx_*`) được dùng chung cho cả `quality_control` và `tien_do_san_xuat`.

**Cách làm**:

1. Trong `schema.yml`, model có:
   ```yaml
   meta:
     dashboard:
       - quality_control
       - tien_do_san_xuat
   ```
2. Trên UI **Manage dbt Models**:
   - Tick cả 2 dashboards cho model tương ứng.
3. Trong từng dashboard config (`quality_control`, `tien_do_san_xuat`):
   - Bật `dbt_mode = auto`, `airbyte_mode = auto`, bấm **“Lưu thông tin chung”**:
     - Mỗi dashboard sẽ tự lấy đúng danh sách models & Airbyte connections tương ứng với `meta.dashboard`.

---

#### User story 3: Điều chỉnh chính sách sync cho bảng tĩnh / archive

**Bối cảnh**: Bạn muốn:
- Không sync lại các connections ingest từ file (ít thay đổi)
- Dừng sync các bảng đã archive (`Bagheader2025`, `Baghistory2025`…)

**Thao tác**:

1. Vào **Airbyte Sync Overview**:
   - Quan sát danh sách `file__*` và `mssql__*2024`, `*2025`.
2. Cho từng connection:
   - Tick **Static** cho `file__*` (interval 7 ngày trong policy).
   - Tick **Archived** cho các connection theo năm cũ (policy sẽ luôn skip).
   - Nếu muốn tắt hẳn: tick **Skip**.
3. Bấm **“Lưu policy”**:
   - Bảng `dbo.airbyte_sync_policy` sẽ lưu các flag này.
   - Khi DAG chạy, `should_run_airbyte_sync()` sẽ dùng các policy này để quyết định skip hay chạy từng Airbyte connection.

---

### 5. Tổng kết

DAG UI Config giúp bạn:

- **Thiết kế và sinh pipeline DAG chuẩn** cho mỗi dashboard Power BI:
  - Airbyte sync (theo policy)
  - dbt run (auto từ metadata)
  - Power BI refresh
  - Audit log & Telegram
- **Quản lý metadata tập trung** trong Postgres:
  - Dashboard config, Airbyte connections, dbt models, sync policy
- **Giảm tối đa thao tác thủ công**:
  - Không cần nhớ `connection_id`, model list
  - Không cần sửa nhiều file code mỗi lần thay đổi
- **Đảm bảo dữ liệu báo cáo**:
  - Luôn được refresh đúng chu kỳ, đủ bước, có kiểm soát chi phí & tải hệ thống (nhờ Airbyte Sync Policy).