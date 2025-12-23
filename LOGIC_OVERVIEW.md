## Tổng quan kiến trúc & luồng xử lý

Project này là một **data platform end-to-end** xoay quanh:
- **dbt-airflow library (`dbt_airflow/`)**: render dbt project thành các Airflow Task/TaskGroup chi tiết theo từng model/seed/snapshot/test.
- **Hệ DAG Airflow thực thi nghiệp vụ (`src/dags/`)**: orchestration các flow ETL/ELT, Airbyte sync, dbt transform, Spark job.
- **Job Spark độc lập (`src/jobs/`)**: xử lý ELT từ MSSQL sang PostgreSQL.
- **Cấu hình hạ tầng & kết nối (`src/config/`)**: cấu hình Spark, JDBC, schema dữ liệu.
- **dbt project (`dbt_project/`)**: định nghĩa model, seed, snapshot, test cho warehouse.

### Thành phần chính

- **`dbt_airflow/`**  
  - `core/config.py`: 
    - `DbtAirflowConfig`: cấu hình cho cách dbt-airflow build DAG (tạo sub TaskGroup, extra tasks, execution operator, filter theo tags, các flag dbt như `select`, `exclude`, `full_refresh`, `warn_error`, ...). Có validate `execution_operator` phải thuộc tập `ExecutionOperator` (BASH / KUBERNETES).
    - `DbtProfileConfig`: thông tin `profiles_path` và `target` dbt.
    - `DbtProjectConfig`: `project_path` và `manifest_path` dùng để đọc `manifest.json`.
  - `core/task.py`: 
    - `AirflowTask`: type cơ sở, có `task_id`.
    - `ExtraTask`: mô tả một task tùy biến chèn thêm vào DAG (operator Airflow, args, upstream/downstream, task_group).
    - `DbtAirflowTask`: đại diện cho một dbt resource trong Airflow (model/seed/snapshot/test). Tự suy ra:
      - `dbt_operator` tương ứng (BashOperator / KubernetesPodOperator cho run/test/seed/snapshot).
      - `model_name` từ `manifest_node_name` (hoặc từ upstream nếu là test).
  - `core/task_list.py`:
    - `TaskList`: list chuyên biệt chứa `AirflowTask`, enforce:
      - Chỉ nhận `AirflowTask`.
      - Không cho trùng `task_id`.
    - `find_task_by_id`, `get_statistics()`: thống kê số lượng models/tests/snapshots/seeds/extra_tasks.
  - `core/task_builder.py`:
    - `DbtAirflowTaskBuilder` là **trái tim mapping manifest dbt → TaskList**.
    - Bước xử lý:
      1. **Load manifest** từ `manifest_path` (json) → `Manifest` (pydantic model). Nếu không tồn tại hoặc rỗng → raise `ManifestNotFound` / `ManifestDataNotFound`.
      2. **Lọc theo tags** (include/exclude) thông qua `Manifest.load`.
      3. Xác định **tập node có test** (`_get_nodes_with_tests`) để sau đó sinh thêm test task.
      4. Với mỗi node loại `model/seed/snapshot` → tạo `DbtAirflowTask` (`_create_tasks_with_tests`), nếu có test → sinh thêm một `DbtAirflowTask` loại test.
      5. **Cập nhật dependency** (`_update_dependencies`): mọi chỗ phụ thuộc vào model/seed/snapshot có test sẽ được chuyển sang phụ thuộc vào test task tương ứng, giúp bảo đảm khi có test thì downstream phụ thuộc vào kết quả test, không chỉ run.
      6. **Thêm ExtraTask** người dùng truyền vào (`_add_extra_tasks`):
         - Append vào `TaskList`.
         - Re-wire dependency giữa extra task và downstream sao cho:
           - Gỡ bỏ dependency cũ parent → downstream (nếu có).
           - Thay bằng parent → extra → downstream (downstream.upstream thêm extra task).
      7. Trả về `TaskList` kèm thống kê số lượng resources (log).
  - `core/task_group.py`:
    - `DbtTaskGroup(TaskGroup)`: component chính để dùng trong DAG Airflow.
    - Trong `__init__`:
      - Nhận `DbtProjectConfig`, `DbtProfileConfig`, `DbtAirflowConfig`.
      - Tạo `DbtAirflowTaskBuilder` với `manifest_path`, `extra_tasks`, `execution_operator`, `include_tags`, `exclude_tags`.
      - Gọi `build_tasks()` để lấy `TaskList` (dbt tasks + extra tasks).
      - `_build_nested_task_groups()`:
        - Nếu `create_sub_task_groups=True` → dựa trên `task.task_group` của từng `DbtAirflowTask` để tạo sub `TaskGroup` theo folder structure trong dbt (fqn).
      - `_build_airflow_tasks()`:
        - Cho từng `DbtAirflowTask`:
          - Gọi `task.dbt_operator(...)` để sinh Airflow Operator (Bash/K8s) với các kwargs:
            - `dbt_target_profile`, `dbt_profile_path`, `dbt_project_path`.
            - `select=[task.model_name] + select_extra`.
            - Các flag khác: `exclude`, `full_refresh`, `no_write_json`, `variables`, `no_partial_parse`, `warn_error`, `warn_error_options`.
            - `task_group` (nếu thuộc nested group).
            - Merge `operator_kwargs` chung với kwargs riêng theo `resource_type` (model/seed/snapshot/test).
        - Cho từng `ExtraTask`: tạo operator bằng `task.operator(task_id=..., **task.operator_args)`.
        - Sau đó loop lại toàn bộ tasks để **áp dependencies**:
          - Với mỗi task, từng `upstream_task_id` sẽ được link bằng `airflow_tasks[task.task_id] << airflow_tasks[upstream_task]`.
  - `parser/dbt.py`:
    - Định nghĩa **schema & logic parse manifest dbt**:
      - `DbtResourceType`: enum (model, test, snapshot, seed, operation).
      - `NodeDeps`: danh sách `nodes` (upstream), validator tự filter để chỉ giữ dependency thuộc loại model/seed/snapshot (test sẽ do dbt-airflow tạo).
      - `Node`: cấu trúc một node trong manifest (resource_type, depends_on, fqn, tags, package_name, name, task_group).
        - `task_group` được suy ra từ `fqn`:
          - snapshot dùng index khác (tg_idx = -3), các loại khác dùng gần cuối (`fqn[-2]` hoặc fallback `fqn[0]`).
      - `Manifest`:
        - Giữ `nodes` đã filter chỉ các loại `model/seed/snapshot/test`.
        - `get_statistics()` đếm số lượng từng loại.
        - `load(data, include_tags, exclude_tags)`:
          - Nếu `include_tags` → `include_by_tags`:
            - Giữ node có tags nằm trong `include_tags`.
            - Thêm vào các test node có dependency tới các node đã giữ.
            - Cập nhật lại dependencies để chỉ reference tới node còn tồn tại.
          - Nếu `exclude_tags` → `exclude_by_tags`:
            - Bỏ các node có tag thuộc `exclude_tags`, rồi thêm test node tương tự ở trên.

- **`dbt_airflow/operators/`**  
  - `execution.py`: enum `ExecutionOperator` (BASH, KUBERNETES) để chọn loại operator tương ứng.
  - `bash.py`, `kubernetes.py`, `base.py`: triển khai các operator thực thi lệnh dbt dưới dạng BashOperator hoặc KubernetesPodOperator (không liệt kê chi tiết trong file này nhưng được `DbtAirflowTask.get_dbt_operator` sử dụng).

- **`src/config/config_services.py`**  
  - `ServiceConfig`: cấu hình địa chỉ dịch vụ (spark, mssql, postgres) theo key, trả về:
    - `addr = "<hostname>:<port>"`.
    - `uri = "<service>://<addr>"`.
  - `get_default_SparkConf()`:
    - Khởi tạo `SparkConf` với các key mặc định:
      - Timezone `Asia/Ho_Chi_Minh`.
      - `spark.driver.extraClassPath` & `spark.executor.extraClassPath` trỏ đến `/opt/spark/jars/*` (JDBC drivers).
      - Bật adaptive execution, tinh chỉnh shuffle partitions và Arrow.
  - `DBConfig`:
    - `MSSQL`: JDBC URL tới `Production_bck` với thông tin user/password/driver/table = `BagHistory2025`.
    - `POSTGRES`: JDBC URL tới Postgres, schema `dev`, table `baghistory2025`.
  - `SparkSchema`:
    - Chứa schema chi tiết cho `raw_baghistory2025` dùng cho structured read từ MSSQL bằng PySpark.

- **`src/jobs/elt_baghistory2025.py`**  
  - Tạo `SparkSession` với `get_default_SparkConf`.
  - **Luồng ELT**:
    1. Đọc dữ liệu từ MSSQL qua JDBC: URL & credentials từ `DBConfig.MSSQL`.
    2. Viết dữ liệu sang PostgreSQL qua JDBC:
       - URL & schema/table từ `DBConfig.POSTGRES`.
       - Mode `overwrite` (ghi đè).
  - Job này thường được gọi từ DAG Spark trong Airflow.

- **`src/dags/elt_baghistory2025_dag.py`**  
  - DAG `elt_baghistory2025_dag` (schedule thủ công hoặc `@daily`, hiện là `None`):
    - Dùng `SparkSubmitOperator`:
      - `application='/opt/airflow/jobs/elt_baghistory2025.py'` (job Spark bên trên).
      - `conn_id='spark_default'` trỏ tới Spark cluster.
      - Kèm các JAR: MSSQL / PostgreSQL driver.
      - Thiết lập core/memory và classpath cho driver/executor.
  - **Luồng**:
    - Airflow trigger DAG → SparkSubmitOperator chạy script Spark → Spark đọc MSSQL, ghi Postgres.

- **`src/dags/flow_run_dbt_seed.py`**  
  - DAG `dbt_seed_requests`:
    - Dùng `BashOperator` để chạy:
      - `dbt seed` với `profiles-dir` và `project-dir` trỏ về `/opt/airflow/dbt_project`.
      - `--select requests_phan_hoi hang_khach_tra_ve_nam_2025`.
  - Mục tiêu: seed dữ liệu một số bảng dbt theo lịch (17:00 giờ VN).

- **`src/dags/flow_hao_hut_vang.py`**  
  - DAG `flow_hao_hut_vang`:
    - Chạy theo cron `"25 0-14 * * *"` (mỗi giờ từ 07:25 tới 21:25 VN nếu server UTC).
    - Task chính `dbt_task` (BashOperator):
      - Dọn `.ipynb_checkpoints` trong models.
      - Gọi `dbt run` với `--profiles-dir /opt/airflow/dbt_project/profiles`, `--project-dir /opt/airflow/dbt_project`, `--debug`.
      - `--select` các models liên quan đến hao hụt vàng: `haohut_stg_...`, `haohut_dim_...`, `haohut_fact_...`.
  - Đây là flow pure dbt (không Airbyte), chạy transform phần gold-loss.

- **`src/dags/flow_productivity.py`**  
  - DAG `flow_productivity`:
    - `AirbyteTriggerSyncOperator` (`extract_data`) dùng `airbyte_conn_id="airbyte_connection"`, `connection_id` cố định.
    - Sau đó `dbt_task` (BashOperator):
      - Dọn `.ipynb_checkpoints`.
      - Gọi `dbt run` target `prod` với danh sách models:
        - `stg_department`, `stg_employee`, `stg_hr_employee`, `stg_hr_checkinout`, `stg_productivity_factory`, ...
        - `dim_date`, `dim_departments`, `dim_employee`, `fact_productivity`, `fact_checkinout`, `dim_hr_employee`.
    - Dependency: `extract_data >> dbt_task`.
  - Mục tiêu: từ dữ liệu raw/replicated bởi Airbyte → dbt staging → dimension/fact về năng suất.

- **`src/dags/flow_quality_control.py`**  
  - DAG `flow_quality_control` (bản refactor, phần cũ comment lại):
    - `start` (BashOperator): log bắt đầu flow.
    - 5 task Airbyte chạy song song:
      - `extract_bag`, `extract_bagheader2025`, `extract_baghistory2025`, `extract_order`, `extract_mistake` (5 `connection_id` tương ứng).
    - `dbt_run` (BashOperator):
      - Dọn `.ipynb_checkpoints`.
      - `dbt run --target prod` với danh sách models liên quan chất lượng & bag process:
        - `stg_bagheader`, `stg_mistakehistory`, `stg_mistake`, `stg_employee_mistake`, `stg_baghistory`, ...
        - `dim_bag`, `dim_employee_mistake`, `dim_mistake`, `dim_workcenter`, `fact_bag_process`, `fact_mistakehistory`.
    - `end` (BashOperator): log kết thúc.
    - Luồng: `start` → [5 Airbyte sync song song] → `dbt_run` → `end`.

- **`src/dags/flow_tien_do_san_xuat.py`**  
  - DAG `flow_tien_do_san_xuat`:
    - Tương tự `flow_hao_hut_vang` nhưng tập trung vào tiến độ sản xuất:
      - Chạy `dbt run` cho các models: `stg_bagheader`, `khsx_stg_orderdetail`, `khsx_stg_orderheader`, `khsx_stg_baghistory`, `khsx_stg_tblpacking`, `khsx_stg_tblinvoice`, `khsx_stg_tblBagMissingComp`, `khsx_stg_mpdope`, `khsx_stg_bag_department`, `stg_productivity_factory`, `stg_hr_checkinout`, `khsx_stg_tblefficdetail`, `khsx_dim_mpdope`, `khsx_dim_order`, `khsx_dim_bag`, `khsx_fact_mpdope_itemno`, `khsx_fact_productivity_department`, `fact_productivity`, `khsx_fct_bag_summary`.
    - Đây là pipeline dbt tập trung vào dữ liệu sản xuất (kế hoạch & thực tế).

## Luồng dữ liệu end-to-end

1. **Ingest / Replicate dữ liệu nguồn**
   - Một số pipeline dùng **Airbyte**:
     - Nhận dữ liệu từ source (MSSQL/ERP/others) → load sang warehouse staging (thường là Postgres/BigQuery).
     - Scale theo từng connection ID cho từng domain (bag, order, mistake, productivity, ...).
   - Một số pipeline dùng **Spark job trực tiếp** (`elt_baghistory2025_dag` + `elt_baghistory2025.py`):
     - Spark đọc MSSQL (JDBC) → transform nhẹ (nếu có) → ghi sang Postgres (schema `dev`).

2. **Transform bằng dbt (`dbt_project/`)**
   - Các DAG `flow_*` gọi `dbt run` / `dbt seed`:
     - `--profiles-dir /opt/airflow/dbt_project/profiles`.
     - `--project-dir /opt/airflow/dbt_project`.
     - Chạy theo subset models thông qua `--select` để tối ưu thời gian:
       - domain sản xuất (`khsx_*`, `fact_productivity`, ...),
       - domain quality control,
       - domain hao hụt vàng,
       - seeds phục vụ báo cáo (`requests_phan_hoi`, ...).
   - dbt chịu trách nhiệm:
     - Chuẩn hoá nguồn thành bảng staging (`stg_*`).
     - Xây dựng dimension & fact tables: `dim_*`, `fact_*`.
     - Định nghĩa tests (unique, not null, relationships, ...).

3. **Orchestration bằng Airflow**
   - DAGs trong `src/dags/` điều phối:
     - Thời điểm chạy (cron) theo giờ VN.
     - Trật tự: Start → (Airbyte ingest hoặc Spark job) → dbt run/seed → End.
   - Sử dụng operator:
     - `BashOperator` cho dbt CLI.
     - `AirbyteTriggerSyncOperator` cho ingest.
     - `SparkSubmitOperator` cho job Spark.

4. **Tích hợp dbt-airflow (ở mức thư viện)**
   - Thư mục `dbt_airflow/` cho phép một **cách tiếp cận chi tiết hơn**:
     - Thay vì 1–2 task `dbt run` / `dbt test` cho cả project, nó tạo:
       - Một `TaskGroup` gồm nhiều task tương ứng từng resource (model/seed/snapshot/test).
       - Các test task được tự sinh & liên kết lại dependency để downstream phụ thuộc vào test.
       - Cho phép inject `ExtraTask` trước/sau một subset models/test (ví dụ: gửi notification, chạy script bổ sung).
     - Tag-based filtering giúp build DAG chỉ cho 1 domain (ví dụ chỉ `quality_control`, chỉ `production`, ...).

## Gợi ý sử dụng & mở rộng

- **Đọc nhanh logic**:
  - Xem DAG theo domain trong `src/dags/`:
    - `flow_quality_control.py`: domain chất lượng, nhiều Airbyte + dbt.
    - `flow_productivity.py`: domain năng suất nhân sự & factory.
    - `flow_hao_hut_vang.py`: domain hao hụt vàng.
    - `flow_tien_do_san_xuat.py`: domain tiến độ sản xuất.
    - `elt_baghistory2025_dag.py`: pipeline Spark-based cho bảng `baghistory2025`.
- **Mở rộng pipeline**:
  - Khi thêm nguồn mới:
    - Tạo Airbyte connection (hoặc Spark job) tương ứng.
    - Thêm dbt models `stg_*`, `dim_*`, `fact_*`.
    - Tạo DAG mới (hoặc mở rộng DAG hiện có) để trigger Airbyte/Spark + dbt.
  - Khi muốn kiểm soát từng model/test:
    - Sử dụng `DbtTaskGroup` từ `dbt_airflow.core.task_group` để render chi tiết manifest dbt thành TaskGroup trên Airflow.


