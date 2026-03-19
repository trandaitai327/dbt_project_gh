# INC-20260309-001: pg-dwh OOM Kill → Mất container sau Docker daemon restart

| Thông tin | Chi tiết |
|-----------|----------|
| **Mã sự cố** | INC-20260309-001 |
| **Severity** | P1 — Critical |
| **Thời gian phát hiện** | 2026-03-09 08:13 (UTC+7) |
| **Thời gian khắc phục** | 2026-03-09 08:30 (UTC+7) |
| **Thời gian downtime** | ~25 giờ (từ lúc docker stop đến lúc khôi phục) |
| **Thành phần bị ảnh hưởng** | pg-dwh (PostgreSQL Data Warehouse) |
| **Người xử lý** | DevOps team |

## 1. Mô tả sự cố

Container `pg-dwh` (PostgreSQL Data Warehouse chính, port 5432) hoàn toàn biến mất khỏi Docker sau khi Docker daemon restart. Database không phản hồi, không có process nào lắng nghe trên port 5432. Toàn bộ pipeline dữ liệu (Airbyte ingestion, dbt transformation, Power BI refresh) bị gián đoạn.

## 2. Ảnh hưởng

- **Airbyte**: Tất cả sync jobs tới PostgreSQL DWH thất bại
- **dbt**: Không chạy được transformation (profiles.yml trỏ tới 172.17.90.120:5432)
- **Power BI**: Refresh data thất bại
- **Airflow DAGs**: Các DAG ghi dữ liệu vào DWH đều lỗi
- **Dữ liệu**: Không bị mất (data trên bind mount `/data/postgresql/` vẫn nguyên vẹn)

## 3. Timeline chi tiết

| Thời gian (UTC) | Sự kiện |
|------------------|---------|
| 2026-03-07 07:01:25 | **Kernel OOM Killer** giết postgres process (PID 3611483) trong container pg-dwh. Memory cgroup usage đạt 4194260 KB / limit 4194304 KB (4 GB). `failcnt = 599,011,136` (599 triệu lần thất bại phân bổ bộ nhớ). |
| 2026-03-07 → 2026-03-08 | PostgreSQL tiếp tục chạy nhưng không ổn định (master process restart workers sau OOM). |
| 2026-03-08 06:57:05 | Ai đó chạy `docker stop pg-dwh`. PostgreSQL nhận SIGINT (signal 2). |
| 2026-03-08 06:57:15 | Container không tắt được sau 10s → Docker escalate dùng force kill. |
| 2026-03-08 06:57:25 | Vẫn không thoát → Docker dùng direct SIGKILL. Container scope consumed 14h 15min CPU time. |
| 2026-03-08 06:57:16 | Container dừng hẳn, exit code 137. Flag `hasBeenManuallyStopped=true`. |
| 2026-03-09 01:16:52 | Docker daemon restart. Trong quá trình shutdown, pg-dwh gặp lỗi: `"failed to delete container from containerd: DeadlineExceeded"` và `"cannot delete running task"`. |
| 2026-03-09 01:17:13 | Docker daemon lên lại. Container pg-dwh **biến mất hoàn toàn** do: không có restart policy + state corruption giữa Docker và containerd. |
| 2026-03-09 01:27:55 | Tạo lại container với `--memory=8g --restart always`. |
| 2026-03-09 01:28:00 → 01:30:35 | PostgreSQL crash recovery: replay ~5.7 GB WAL trong 155 giây. |
| 2026-03-09 01:30:39 | **Database system is ready to accept connections.** |
| 2026-03-09 01:31:25 | Airbyte tự động reconnect và bắt đầu sync lại dữ liệu BagHistory. |

## 4. Nguyên nhân gốc (Root Cause)

**3 vấn đề chồng chéo:**

### 4.1 Container memory limit quá thấp (4 GB) so với cấu hình PostgreSQL

Kernel log cho thấy:

```
memory: usage 4194260kB, limit 4194304kB, failcnt 599011136
```

Cấu hình PostgreSQL yêu cầu bộ nhớ vượt quá limit:

| Component | Memory |
|-----------|--------|
| shared_buffers (shmem) | 2.07 GB |
| Anonymous memory (connections, work_mem) | 1.72 GB |
| Kernel overhead | 205 MB |
| **Tổng** | **~4 GB → chạm limit** |

Container đã thất bại phân bổ bộ nhớ **599 triệu lần** trước khi bị OOM kill.

### 4.2 Container không có restart policy

Container được tạo bằng lệnh thủ công, thiếu `--restart always`:

```bash
# Lệnh gốc (THIẾU --restart)
docker run -d --name pg-dwh --shm-size=3g -p 5432:5432 \
  -e POSTGRES_PASSWORD=postgres \
  -v /data/postgresql:/var/lib/postgresql/data postgres
```

Khi Docker daemon restart, container không được tự động khởi động lại.

### 4.3 Container không nằm trong docker-compose.yml

`pg-dwh` là standalone container, không được quản lý bởi docker-compose → không có quản lý lifecycle tập trung, dễ bị bỏ sót khi bảo trì.

## 5. Hướng xử lý

### 5.1 Tạo lại container với cấu hình cải thiện

```bash
docker run -d \
  --name pg-dwh \
  --shm-size=3g \
  --memory=8g \
  --restart always \
  -p 5432:5432 \
  -e POSTGRES_PASSWORD=postgres \
  -v /data/postgresql:/var/lib/postgresql/data \
  --network data_platform_net \
  postgres
```

Thay đổi so với lệnh gốc:

| Parameter | Trước | Sau |
|-----------|-------|-----|
| `--memory` | 4 GB (ẩn) | **8 GB** |
| `--restart` | không có | **always** |
| `--network` | default bridge | **data_platform_net** |

### 5.2 Xác nhận PostgreSQL hoạt động bình thường

```bash
docker exec pg-dwh pg_isready -U postgres
# /var/run/postgresql:5432 - accepting connections

docker exec pg-dwh psql -U postgres -c "SHOW shared_buffers; SHOW work_mem; SHOW max_connections;"
# shared_buffers = 2GB, work_mem = 64MB, max_connections = 200
```

### 5.3 Crash recovery hoàn tất tự động

PostgreSQL tự replay WAL (~5.7 GB) trong 155 giây. Dữ liệu toàn vẹn, không cần can thiệp thủ công.

## 6. Kinh nghiệm rút ra (Lessons Learned)

- [x] **Mọi container production phải có `--restart always`**: Nếu không, container sẽ không tự khởi động lại sau Docker daemon restart hoặc server reboot.
- [x] **Memory limit phải phù hợp với cấu hình ứng dụng bên trong**: Khi set `shared_buffers=2GB` cho PostgreSQL, container cần ít nhất gấp 3-4 lần (6-8 GB) để chứa cả shared memory, work_mem, kernel overhead.
- [x] **Standalone container nên được đưa vào docker-compose**: Quản lý tập trung, dễ reproduce, dễ review cấu hình.
- [x] **Cần monitoring/alert cho container health**: Nếu có alert khi container mất hoặc port 5432 không phản hồi, sự cố sẽ được phát hiện sớm hơn (thay vì downtime 25 giờ).
- [x] **Kiểm tra `failcnt` trước khi tăng PostgreSQL memory settings**: Lệnh `docker stats` hoặc kiểm tra `/sys/fs/cgroup/.../memory.failcnt` giúp phát hiện container đang chạm memory limit trước khi OOM xảy ra.

## 7. Action items

| Hành động | Người phụ trách | Hạn | Trạng thái |
|-----------|-----------------|-----|------------|
| Cân nhắc đưa pg-dwh vào docker-compose.yml | DevOps | 2026-03-16 | Chưa làm |
| Thiết lập health check monitoring cho pg-dwh (port 5432) | DevOps | 2026-03-16 | Chưa làm |
| Review memory limit tất cả container standalone khác | DevOps | 2026-03-23 | Chưa làm |
| Thiết lập alert khi container exit/restart bất thường | DevOps | 2026-03-23 | Chưa làm |
| Backup `postgresql.auto.conf` để dễ reproduce cấu hình | DevOps | 2026-03-16 | Chưa làm |
