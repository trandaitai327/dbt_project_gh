# E2E Data Platform - Tài Liệu Dự Án

## Tổng Quan

**E2E Data Platform** là một nền tảng dữ liệu end-to-end phục vụ cho việc thu thập, xử lý, phân tích và trực quan hóa dữ liệu sản xuất của công ty **Sevago** (ngành sản xuất trang sức vàng).

### Thông Tin Server
- **Server**: warehouse01 (172.17.90.120)
- **User**: devops
- **Path**: `/data/devops/e2e-data-platform`

---

## Kiến Trúc Hệ Thống

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           E2E DATA PLATFORM                                  │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐    ┌────────────┐ │
│  │   SOURCES    │───▶│   AIRBYTE    │───▶│  POSTGRESQL  │───▶│    DBT     │ │
│  │  (MSSQL,     │    │  (Extract)   │    │  (Raw Data)  │    │(Transform) │ │
│  │   APIs)      │    │   :8000      │    │    :5432     │    │            │ │
│  └──────────────┘    └──────────────┘    └──────────────┘    └─────┬──────┘ │
│                                                                     │        │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐          │        │
│  │   POWER BI   │◀───│   AIRFLOW    │◀───│  POSTGRES    │◀─────────┘        │
│  │  (Dashboard) │    │(Orchestrate) │    │ (Data Mart)  │                   │
│  │              │    │    :7000     │    │  schema:core │                   │
│  └──────────────┘    └──────────────┘    └──────────────┘                   │
│                                                                              │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐                   │
│  │   TELEGRAM   │◀───│    SPARK     │    │   LAKEHOUSE  │                   │
│  │   (Alerts)   │    │  (Big Data)  │    │(Trino/Minio) │                   │
│  └──────────────┘    └──────────────┘    └──────────────┘                   │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## Stack Công Nghệ

| Component | Technology | Version | Port | Mô tả |
|-----------|------------|---------|------|-------|
| Orchestration | Apache Airflow | 2.10.5 | 7000 | Điều phối workflows |
| Data Ingestion | Airbyte | - | 8000 | Extract data từ sources |
| Data Warehouse | PostgreSQL | 13 | 5432 | Lưu trữ dữ liệu |
| Transformation | dbt-core | 1.5.9 | - | Transform data |
| Big Data | Apache Spark | 3.5.7 | - | Xử lý dữ liệu lớn |
| Lakehouse | Trino + Minio | - | 8089, 9010 | Data lakehouse |
| Cache | Redis | latest | 6379 | Celery broker |
| Visualization | Power BI | - | - | Dashboard & reports |
| Notifications | Telegram Bot | - | - | Alerts & notifications |

---

## Cấu Trúc Thư Mục

```
e2e-data-platform/
├── containers/
│   └── airflow/
│       ├── Dockerfile           # Custom Airflow image với Spark
│       ├── airflow.env          # Environment variables
│       └── requirments.txt      # Python dependencies
│
├── src/
│   ├── dags/                    # Airflow DAGs
│   │   ├── flow_produtivity.py         # Pipeline năng suất lao động
│   │   ├── flow_powerbi_refresh.py     # Refresh Power BI dataset
│   │   ├── flow_customer_clv_prediction.py  # Dự đoán CLV khách hàng
│   │   ├── flow_rfm_customer_segmentation.py # Phân khúc khách hàng RFM
│   │   ├── flow_quality_control.py     # Kiểm soát chất lượng
│   │   ├── flow_hao_hut_vang.py        # Hao hụt vàng
│   │   ├── flow_tien_do_san_xuat.py    # Tiến độ sản xuất
│   │   └── lakehouse/                  # DAGs cho lakehouse
│   │
│   ├── jobs/                    # Python jobs/scripts
│   │   ├── clv_customer_analysis.py    # BG-NBD + Gamma-Gamma CLV model
│   │   ├── rfm_customer_segmentation.py # RFM + KMeans clustering
│   │   └── elt_baghistory2025.py       # Spark ETL job
│   │
│   ├── plugins/                 # Airflow plugins
│   ├── config/                  # Configuration files
│   └── logs/                    # Airflow logs
│
├── dbt_project/                 # DBT project
│   ├── dbt_project.yml          # DBT configuration
│   ├── profiles/
│   │   └── profiles.yml         # Database connection profiles
│   ├── models/
│   │   ├── staging/             # Staging models (views)
│   │   └── marts/               # Mart models (tables)
│   ├── seeds/                   # Seed data (CSV)
│   ├── macros/                  # DBT macros
│   ├── snapshots/               # SCD Type 2 snapshots
│   └── tests/                   # Data tests
│
├── scripts/
│   ├── start_services.sh        # Khởi động services
│   └── stop_services.sh         # Dừng services
│
├── docker-compose.yml           # Main Docker Compose
├── docker-compose.spark.yml     # Spark configuration
├── pyproject.toml               # Python project config
└── logs/                        # Application logs
```

---

## Chi Tiết Các Components

### 1. Apache Airflow

#### Configuration
- **Executor**: CeleryExecutor (với Redis broker)
- **Database**: PostgreSQL
- **Image**: Custom build từ `apache/airflow:2.10.5-python3.9`
- **Additional packages**: Spark 3.5.7, dbt, scikit-learn, lifetimes

#### Services
| Service | Mô tả |
|---------|-------|
| airflow-webserver | Web UI (:7000) |
| airflow-scheduler | Task scheduler |
| airflow-worker | Celery worker |
| airflow-triggerer | Async task triggerer |

#### Credentials
```
Username: airflow
Password: airflow
URL: http://172.17.90.120:7000
```

### 2. Airflow DAGs

#### 2.1 flow_productivity
**Mục đích**: Pipeline chính cho dashboard năng suất lao động

**Schedule**: `*/55 23-23,0-14 * * *` (UTC) - Chạy mỗi 55 phút từ 6:00 - 21:00 VN

**Tasks**:
```
trigger_airbyte → dbt_task → refresh_powerbi_dataset
```

**Chi tiết**:
1. **trigger_airbyte**: Sync dữ liệu từ MSSQL qua Airbyte
2. **dbt_task**: Chạy DBT models:
   - staging: `stg_department`, `stg_employee`, `stg_hr_employee`, `stg_hr_checkinout`, `stg_productivity_factory`
   - marts: `dim_date`, `dim_departments`, `dim_employee`, `fact_productivity`, `fact_checkinout`, `dim_hr_employee`
3. **refresh_powerbi_dataset**: Refresh Power BI dataset và đợi hoàn thành

**Notifications**: Telegram alerts cho success/failure

#### 2.2 flow_powerbi_refresh
**Mục đích**: Refresh Power BI dataset độc lập

**Schedule**: Mỗi 90 phút

**Allowed times (VN)**: 8:30, 10:00, 11:30, 13:00, 14:30, 16:00, 17:30, 19:00, 20:30, 3:00

#### 2.3 flow_customer_clv_prediction
**Mục đích**: Dự đoán Customer Lifetime Value

**Schedule**: `0 4 1 1,4,7,10 *` - 04:00 ngày 1 của mỗi quý (Jan, Apr, Jul, Oct)

**Model**: BG-NBD + Gamma-Gamma
- Frequency: Số lần mua trong quá khứ
- Recency: Thời gian từ lần mua cuối
- Monetary: Giá trị đơn hàng trung bình
- CLV: Giá trị vòng đời khách hàng dự đoán

#### 2.4 flow_rfm_customer_segmentation
**Mục đích**: Phân khúc khách hàng theo RFM + KMeans

**Model**: RFM Analysis + KMeans (K=8)
- **R**ecency: Lần mua gần nhất
- **F**requency: Tần suất mua
- **M**onetary: Giá trị mua

### 3. DBT Project

#### Profiles
```yaml
my_project:
  target: dev
  outputs:
    dev:
      type: postgres
      host: 172.17.90.120
      user: postgres
      password: postgres
      port: 5432
      dbname: postgres
      schema: test
      threads: 8
    prod:
      type: postgres
      schema: core
```

#### Seeds (Static Data)
| File | Mô tả |
|------|-------|
| `customer_base.csv` | Danh sách khách hàng cơ sở |
| `seed_dim_department.csv` | Dimension phòng ban |
| `haohut_stg_worker_team.csv` | Mapping worker team cho hao hụt |
| `emp_to_truong_to_pho.csv` | Mapping nhân viên - tổ trưởng/phó |
| `hang_khach_tra_ve_nam_2025.csv` | Hàng khách trả về 2025 |
| `hang_khach_tra_ve_nam_2026.csv` | Hàng khách trả về 2026 |
| `wc_quan_ly_tien_do.csv` | Work center quản lý tiến độ |
| `worker_team.csv` | Danh sách team worker |

#### Model Layers

##### Staging Layer (Views)
Models chuẩn hóa dữ liệu raw:

| Model | Mô tả |
|-------|-------|
| `stg_baghistory` | Lịch sử bag sản xuất |
| `stg_hr_employee` | Thông tin nhân viên HR |
| `stg_hr_checkinout` | Dữ liệu chấm công |
| `stg_productivity_factory` | Năng suất nhà máy |
| `stg_daily_output_of_factory` | Sản lượng hàng ngày |
| `khsx_stg_*` | Staging cho module KHSX |
| `haohut_stg_*` | Staging cho module hao hụt vàng |

##### Marts Layer (Tables)
Models phục vụ reporting:

**Dimension Tables**:
| Model | Mô tả |
|-------|-------|
| `dim_date` | Dimension ngày |
| `dim_employee` | Dimension nhân viên |
| `dim_departments` | Dimension phòng ban |
| `dim_bag` | Dimension bag sản xuất |
| `dim_customer` | Dimension khách hàng |
| `khsx_dim_*` | Dimensions cho KHSX |

**Fact Tables**:
| Model | Mô tả |
|-------|-------|
| `fact_productivity` | Năng suất lao động |
| `fact_checkinout` | Chấm công |
| `fact_mistakehistory` | Lịch sử lỗi sản xuất |
| `fact_bag_process` | Tiến trình bag |
| `khsx_fact_leadtime_*` | Lead time sản xuất |
| `haohut_fact_*` | Facts hao hụt vàng |

### 4. PostgreSQL Databases

| Database | Port | Schema | Mô tả |
|----------|------|--------|-------|
| airflow | 5432 | public | Airflow metadata |
| postgres | 5432 | test | Development |
| postgres | 5432 | core | Production |
| postgres-sakila | 5434 | public | Sample data |
| pg-dwh | 5432 | - | Data warehouse chính |

### 5. Airbyte Connections

**URL**: http://172.17.90.120:8000

**Connections**:
- MSSQL → PostgreSQL (production data sync)
- Connection ID: `5d8746cf-9c13-4979-9d87-c3a44a72130d`

### 6. Power BI Integration

#### Configuration
```python
WORKSPACE_ID = "974c50a4-a661-4488-a928-50d8c26cfe4e"
DATASET_ID = "cd9238f9-deb2-4164-8ac8-10a1fac31d65"  # Năng suất
DATASET_ID = "df1cc996-5552-4b8e-bec3-730e868db1f9"  # KHSX
```

#### Authentication
- Azure AD Service Principal
- OAuth2 client credentials flow

### 7. Telegram Notifications

**Bot**: @power_bi_refresh_bot

**Groups**:
- Success: Sevago Data Pipeline Operation
- Failed: Sevago Data Pipeline Alert

**Variables**:
```
TELEGRAM_BOT_TOKEN
TELEGRAM_SUCCESS_GROUP_CHAT_ID
TELEGRAM_FAILED_CHAT_ID
```

---

## Business Domain

### Ngành nghề: Sản xuất trang sức vàng

### Các module chính:

#### 1. Năng Suất Lao Động (Productivity)
- Theo dõi giờ làm việc, OT, nghỉ phép
- Tính hiệu suất theo ngày/tháng
- Đánh giá theo thâm niên

**Metrics**:
- `daily_efficiency` = actual_time / target_time
- `monthly_efficiency` = monthly_actual / monthly_target
- Thâm niên: 0-3, 4-5, 5-6, 7-12, >12 tháng

#### 2. Kế Hoạch Sản Xuất (KHSX)
- Quản lý đơn hàng (Order)
- Theo dõi Bag (lô hàng)
- Lead time analysis
- Tiến độ sản xuất

**Entities**:
- Order → OrderDetail → Bag → BagHistory
- WorkCenter (công đoạn sản xuất)

#### 3. Hao Hụt Vàng
- Theo dõi vàng vào/ra
- Tính toán hao hụt theo công đoạn
- Gold journal & refining

#### 4. Kiểm Soát Chất Lượng
- Mistake history (lịch sử lỗi)
- Employee mistakes
- Quality metrics

#### 5. Phân Tích Khách Hàng
- RFM Segmentation
- CLV Prediction
- Cohort Analysis

---

## Hướng Dẫn Vận Hành

### Khởi động services
```bash
cd /data/devops/e2e-data-platform
docker-compose up -d
```

### Dừng services
```bash
docker-compose stop
# hoặc
./scripts/stop_services.sh
```

### Xem logs
```bash
docker-compose logs -f airflow-webserver
docker-compose logs -f airflow-scheduler
```

### Chạy DBT manually
```bash
docker exec -it e2e-data-platform-airflow-worker-1 bash
dbt run --profiles-dir /opt/airflow/dbt_project/profiles \
        --project-dir /opt/airflow/dbt_project \
        --target prod
```

### Kiểm tra DAG status
```bash
# Airflow UI
http://172.17.90.120:7000

# CLI
docker exec -it e2e-data-platform-airflow-worker-1 \
  airflow dags list
```

---

## Airflow Variables

| Variable | Mô tả |
|----------|-------|
| `POWER_BI_TENANT_ID` | Azure AD Tenant ID |
| `POWER_BI_CLIENT_ID` | App Client ID |
| `POWER_BI_CLIENT_SECRET` | App Client Secret |
| `POWER_BI_REQUEST_TIMEOUT` | Request timeout (default: 120s) |
| `POWER_BI_REFRESH_WAIT_TIMEOUT` | Max wait for refresh (default: 3600s) |
| `POWER_BI_REFRESH_POLL_INTERVAL` | Poll interval (default: 30s) |
| `TELEGRAM_BOT_TOKEN` | Telegram bot token |
| `TELEGRAM_SUCCESS_GROUP_CHAT_ID` | Group cho success |
| `TELEGRAM_FAILED_CHAT_ID` | Group cho failure |

---

## Kết Nối Với Lakehouse

Project này kết nối với `lakehouse-data-platform` qua:

```yaml
volumes:
  - /data/devops/lakehouse-data-platform/dbt_trino_project:/opt/airflow/dbt_trino_project
  - /data/devops/lakehouse-data-platform/orchestration/airflow/dags:/opt/airflow/dags/lakehouse:ro
  - /data/devops/lakehouse-data-platform/orchestration/airflow/plugins:/opt/airflow/plugins/lakehouse:ro

networks:
  - lakehouse-network
```

**Lakehouse Components**:
- Trino: :8089
- Minio: :9010 (API), :9011 (Console)
- Hive Metastore: :9084

---

## Dependencies

### Python Packages (requirements.txt)
```
dbt-airflow==2.10.0
dbt-postgres==1.5.9
apache-airflow-providers-airbyte==2.1.4
apache-airflow-providers-apache-spark==4.11.0
scikit-learn
dbt-trino==1.5.1
lifetimes==0.11.3
pandas
numpy
scipy
```

---

## Troubleshooting

### 1. DAG không hiển thị
```bash
# Kiểm tra syntax error
docker exec -it e2e-data-platform-airflow-worker-1 \
  python /opt/airflow/dags/your_dag.py
```

### 2. DBT lỗi
```bash
# Chạy với debug
dbt run --debug --target prod
```

### 3. Power BI refresh timeout
- Tăng `POWER_BI_REQUEST_TIMEOUT` trong Airflow Variables
- Kiểm tra firewall/network

### 4. Telegram không gửi được
- Kiểm tra `TELEGRAM_BOT_TOKEN`
- Kiểm tra chat ID (group = số âm)

---

## Contacts

- **Server Admin**: devops@172.17.90.120
- **Telegram Alert Group**: Sevago Data Pipeline Alert
- **Airflow UI**: http://172.17.90.120:7000
- **Airbyte UI**: http://172.17.90.120:8000

---

*Tài liệu được tạo tự động - Cập nhật: 2026-02-05*
