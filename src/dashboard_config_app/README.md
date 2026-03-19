# Dashboard Config App

Ứng dụng Flask quản lý cấu hình tập trung cho các pipeline DAG trong Airflow. Thay vì phải hard-code các thông tin như Airbyte connection IDs, Power BI workspace/dataset IDs, dbt models, và schedule interval trong code, bạn có thể quản lý tất cả qua giao diện web thân thiện.

## 📋 Tổng quan

Dashboard Config App cho phép bạn:

- ✅ **Quản lý cấu hình dashboard/DAG** qua giao diện web
- ✅ **Liên kết Airbyte connections** với từng dashboard (không cần nhớ UUID)
- ✅ **Chọn Power BI datasets** từ danh sách có sẵn
- ✅ **Cấu hình danh sách dbt models** cần chạy cho mỗi dashboard
- ✅ **Thiết lập schedule interval** (cron expression) cho DAG
- ✅ **Lưu trữ tập trung** trong Postgres database (cùng schema với các bảng export)

## 🎯 Yêu cầu hệ thống

### Python Dependencies

Ứng dụng cần các package sau:

```bash
flask>=2.0.0
flask-sqlalchemy>=3.0.0
psycopg2-binary>=2.9.0  # hoặc psycopg2 nếu build từ source
```

### Database

- **Postgres database** (cùng instance với DWH hiện tại)
- Quyền **CREATE TABLE** trong schema `dbo` (hoặc schema bạn chỉ định)
- Các bảng tham khảo (không bắt buộc, nhưng hữu ích):
  - `dbo.airbyte_connections` (từ script `jobs/export_airbyte_connections.py`)
  - `dbo.powerbi_datasets` (từ script `jobs/export_powerbi_datasets.py`)

## ⚙️ Cấu hình

### Biến môi trường

Ứng dụng sử dụng các biến môi trường sau để kết nối Postgres (theo thứ tự ưu tiên):

#### Option 1: DASHBOARD_CONFIG_PG_* (ưu tiên cao nhất)

```bash
export DASHBOARD_CONFIG_PG_HOST=172.17.90.120
export DASHBOARD_CONFIG_PG_PORT=5432
export DASHBOARD_CONFIG_PG_DB=postgres
export DASHBOARD_CONFIG_PG_USER=postgres
export DASHBOARD_CONFIG_PG_PASSWORD=postgres
export DASHBOARD_CONFIG_PG_SCHEMA=dbo  # Optional, default: dbo
```

#### Option 2: POWER_SERVICE_PG_* (fallback)

```bash
export POWER_SERVICE_PG_HOST=172.17.90.120
export POWER_SERVICE_PG_PORT=5432
export POWER_SERVICE_PG_DB=postgres
export POWER_SERVICE_PG_USER=postgres
export POWER_SERVICE_PG_PASSWORD=postgres
export POWER_SERVICE_PG_SCHEMA=dbo
```

#### Option 3: Giá trị mặc định

Nếu không set biến môi trường, app sẽ dùng:
- Host: `172.17.90.120`
- Port: `5432`
- Database: `postgres`
- User: `postgres`
- Password: `postgres`
- Schema: `dbo`

### Secret Key (Optional)

Để bảo mật session, nên set `DASHBOARD_CONFIG_SECRET_KEY`:

```bash
export DASHBOARD_CONFIG_SECRET_KEY="your-secret-key-here"
```

Nếu không set, app sẽ dùng giá trị mặc định (không an toàn cho production).

## 🚀 Chạy ứng dụng

### Cách 1: Dùng Flask CLI (khuyến nghị)

```bash
# Set biến môi trường (nếu cần)
export DASHBOARD_CONFIG_PG_HOST=172.17.90.120
export DASHBOARD_CONFIG_PG_PASSWORD=your_password

# Set Flask app
export FLASK_APP=dashboard_config_app:create_app

# Chạy development server
flask run --host=0.0.0.0 --port=5000
```

### Cách 2: Chạy trực tiếp với Python

```bash
# Từ thư mục src/
python -m dashboard_config_app
```

App sẽ chạy tại: `http://0.0.0.0:5000` (hoặc `http://localhost:5000`)

### Cách 3: Production với Gunicorn

```bash
# Cài gunicorn
pip install gunicorn

# Chạy với gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 "dashboard_config_app:create_app()"
```

## 📖 Hướng dẫn sử dụng UI

### 1. Truy cập ứng dụng

Mở trình duyệt và vào: `http://<host>:5000`

Bạn sẽ thấy trang danh sách dashboards (ban đầu có thể trống).

### 2. Tạo dashboard mới

1. Click nút **"+ Tạo dashboard mới"**
2. Điền form:
   - **Code**: Mã ngắn gọn, unique (ví dụ: `quality_control`, `productivity`)
   - **Name**: Tên hiển thị (ví dụ: "Quản lý chất lượng")
   - **DAG ID**: Tên DAG trong Airflow (ví dụ: `flow_quality_control`)
   - **Schedule Interval**: Cron expression hoặc preset (ví dụ: `0 */12 * * *`, `@daily`)
   - **Description**: Mô tả ngắn gọn (optional)
3. Click **"Lưu"**

### 3. Cấu hình chi tiết dashboard

Sau khi tạo, bạn sẽ được chuyển đến trang chi tiết với 3 tab:

#### Tab 1: Thông tin chung

- Sửa **Code**, **Name**, **DAG ID**, **Schedule Interval**
- Chọn **Power BI Dataset** từ dropdown (dữ liệu lấy từ bảng `dbo.powerbi_datasets`)
- Bật/tắt **Is Active** (nếu tắt, DAG có thể skip khi đọc config)
- Click **"Lưu thay đổi"**

#### Tab 2: Airbyte Connections

- Nhập danh sách connections theo format:
  ```
  key1=connection_id_1
  key2=connection_id_2
  ```
  
  Ví dụ:
  ```
  qc_bag_header_and_history=5e2a74ee-79fb-4358-8ab5-8524f77a5bf1
  qc_bagheader_2025_2026=1f3336e5-4aaa-41a2-8546-b2e64abcc00b
  ```

- **Lưu ý**: 
  - Mỗi dòng = 1 connection
  - Format: `key=connection_id` (không có khoảng trắng quanh dấu `=`)
  - `key` là business key dùng trong DAG code (ví dụ: `qc_bag_header_and_history`)
  - `connection_id` là UUID từ Airbyte (có thể copy từ bảng tham khảo bên phải)

- Click **"Lưu Airbyte Connections"**

#### Tab 3: dbt Models

- Nhập danh sách dbt models, mỗi dòng 1 model:
  ```
  stg_bagheader
  stg_mistakehistory
  dim_bag
  fact_baghistory
  ```

- Thứ tự trong textarea = thứ tự chạy (theo `order_index`)
- Click **"Lưu dbt Models"**

### 4. Xem danh sách dashboards

Trang chủ (`/dashboards`) hiển thị:
- Bảng tất cả dashboards
- Cột: Code, Name, DAG ID, Schedule, Power BI Dataset, Is Active
- Click vào tên dashboard để xem/sửa chi tiết

## 🔗 Tích hợp với DAG Airflow

### Bước 1: Import module config store

Trong file DAG của bạn (ví dụ: `src/dags/flow_quality_control_v2.py`):

```python
from config.dashboard_config_store import load_dashboard_config
```

### Bước 2: Load config từ database

```python
# Code định danh dashboard (phải khớp với "code" trong UI)
DASHBOARD_CODE = "quality_control"

# Load config từ database
dashboard_cfg = load_dashboard_config(DASHBOARD_CODE)
```

### Bước 3: Sử dụng config trong DAG

#### DAG decorator

```python
@dag(
    dag_id=dashboard_cfg.dag_id,  # Thay vì hard-code
    start_date=datetime(2025, 10, 13),
    schedule_interval=dashboard_cfg.schedule_interval,  # Thay vì hard-code
    catchup=False,
    tags=["airbyte", "dbt", "powerbi"],
)
def extract_and_transform():
    ...
```

#### Airbyte connections

```python
from airbyte_common import DEFAULT_AIRBYTE_CONN_ID

extract_bag = AirbyteTriggerSyncOperator(
    task_id="extract_bag",
    airbyte_conn_id=DEFAULT_AIRBYTE_CONN_ID,
    connection_id=dashboard_cfg.airbyte_connections["qc_bag_header_and_history"],  # Thay vì hard-code UUID
    asynchronous=False,
    timeout=3600,
)
```

#### Power BI refresh

```python
from powerbi_common import refresh_powerbi_dataset as common_refresh_powerbi_dataset

def refresh_powerbi_dataset(**context):
    return common_refresh_powerbi_dataset(
        dashboard_cfg.powerbi_workspace_id,  # Thay vì hard-code
        dashboard_cfg.powerbi_dataset_id,   # Thay vì hard-code
        **context,
    )

refresh_powerbi = PythonOperator(
    task_id="refresh_powerbi_dataset",
    python_callable=refresh_powerbi_dataset,
)
```

#### dbt models

```python
from dbt_common import build_dbt_run_bash_command

dbt_run = BashOperator(
    task_id="dbt_run",
    bash_command=build_dbt_run_bash_command(dashboard_cfg.dbt_models),  # Thay vì hard-code list
)
```

### Ví dụ hoàn chỉnh

Xem file `src/dags/flow_quality_control_v2.py` để tham khảo cách tích hợp đầy đủ.

## 🗄️ Cấu trúc Database

App tự động tạo 3 bảng trong schema `dbo` (hoặc schema bạn chỉ định):

### `dashboard_config`

Bảng chính lưu thông tin dashboard/DAG:

- `id`: Primary key
- `code`: Mã unique (ví dụ: `quality_control`)
- `name`: Tên hiển thị
- `description`: Mô tả
- `dag_id`: DAG ID trong Airflow
- `schedule_interval`: Cron expression
- `powerbi_workspace_id`, `powerbi_dataset_id`: Power BI config
- `is_active`: Bật/tắt dashboard
- `created_at`, `updated_at`: Timestamp

### `dashboard_airbyte_connections`

Danh sách Airbyte connections cho mỗi dashboard:

- `id`: Primary key
- `dashboard_id`: Foreign key → `dashboard_config.id`
- `key`: Business key (ví dụ: `qc_bag_header_and_history`)
- `connection_id`: UUID từ Airbyte
- `connection_name`: Tên hiển thị (tự động fill từ `dbo.airbyte_connections` nếu có)

### `dashboard_dbt_models`

Danh sách dbt models cho mỗi dashboard:

- `id`: Primary key
- `dashboard_id`: Foreign key → `dashboard_config.id`
- `model_name`: Tên model dbt
- `order_index`: Thứ tự chạy

## 🔧 Troubleshooting

### Lỗi kết nối database

**Lỗi**: `psycopg2.OperationalError: could not connect to server`

**Giải pháp**:
- Kiểm tra biến môi trường `DASHBOARD_CONFIG_PG_HOST`, `DASHBOARD_CONFIG_PG_PORT`
- Đảm bảo Postgres đang chạy và có thể truy cập từ máy chạy app
- Kiểm tra firewall/network rules

### Lỗi permission

**Lỗi**: `permission denied for schema dbo`

**Giải pháp**:
- Đảm bảo user Postgres có quyền `CREATE TABLE` trong schema `dbo`
- Hoặc chạy: `GRANT ALL ON SCHEMA dbo TO postgres;`

### Không thấy dropdown Power BI / Airbyte

**Nguyên nhân**: Bảng `dbo.powerbi_datasets` hoặc `dbo.airbyte_connections` chưa có dữ liệu.

**Giải pháp**:
- Chạy script export trước:
  ```bash
  python -m jobs.export_powerbi_datasets
  python -m jobs.export_airbyte_connections
  ```

### DAG không đọc được config

**Lỗi**: `KeyError: 'quality_control'` hoặc `dashboard not found`

**Giải pháp**:
- Kiểm tra `DASHBOARD_CODE` trong DAG có khớp với `code` trong database không
- Kiểm tra biến môi trường kết nối DB trong môi trường Airflow
- Xem log Airflow để biết lỗi chi tiết

### App không chạy được

**Lỗi**: `ModuleNotFoundError: No module named 'flask'`

**Giải pháp**:
- Cài dependencies:
  ```bash
  pip install flask flask-sqlalchemy psycopg2-binary
  ```

## 📝 Notes

- App tự động tạo bảng khi khởi động lần đầu (nếu chưa có)
- Schema mặc định là `dbo` (có thể override qua biến môi trường)
- Trong production, nên dùng reverse proxy (nginx) và WSGI server (gunicorn/uwsgi)
- Secret key nên được set trong production để bảo mật session

## 🔐 Security

⚠️ **Lưu ý**: App hiện tại chưa có authentication/authorization. Trong production, bạn nên:

- Thêm authentication (ví dụ: Flask-Login, Flask-Security)
- Sử dụng HTTPS
- Giới hạn IP truy cập (firewall/nginx)
- Set `DASHBOARD_CONFIG_SECRET_KEY` mạnh

## 📚 Tài liệu liên quan

- Module đọc config trong DAG: `src/config/dashboard_config_store.py`
- Ví dụ DAG tích hợp: `src/dags/flow_quality_control_v2.py`
- Script export metadata:
  - `src/jobs/export_airbyte_connections.py`
  - `src/jobs/export_powerbi_datasets.py`
