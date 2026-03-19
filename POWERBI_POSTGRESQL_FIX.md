# Power BI PostgreSQL Connection Fix

## 🔴 Vấn Đề Ban Đầu

**Lỗi Power BI**: `PostgreSQL: Exception while reading from stream`

### Nguyên Nhân
Khi Power BI refresh data từ PostgreSQL DWH (container `pg-dwh`), connection bị timeout giữa chừng khi đang transfer data lớn. PostgreSQL logs cho thấy:
```
LOG: could not receive data from client: Connection timed out
```

---

## ✅ GIẢI PHÁP ĐÃ ÁP DỤNG

### 1. Cấu Hình PostgreSQL (container pg-dwh)

#### a. Client Connection Check Interval
```sql
ALTER SYSTEM SET client_connection_check_interval = 10000; -- 10 seconds
SELECT pg_reload_conf();
```
- PostgreSQL sẽ check connection mỗi 10 giây
- Phát hiện sớm nếu client bị disconnect

#### b. Work Memory
```sql
ALTER SYSTEM SET work_mem = '64MB'; -- Tăng từ 32MB
```
- Giúp queries lớn chạy nhanh hơn
- Giảm disk I/O

### 2. System-Level TCP Keepalive

#### Cấu hình áp dụng:
```bash
# Áp dụng ngay
sudo sysctl -w net.ipv4.tcp_keepalive_time=60
sudo sysctl -w net.ipv4.tcp_keepalive_intvl=10
sudo sysctl -w net.ipv4.tcp_keepalive_probes=6

# Lưu vĩnh viễn trong /etc/sysctl.conf
net.ipv4.tcp_keepalive_time = 60    # Send keepalive sau 60s idle
net.ipv4.tcp_keepalive_intvl = 10   # Retry mỗi 10s
net.ipv4.tcp_keepalive_probes = 6   # 6 lần thất bại → đóng connection
```

#### Cách hoạt động:
1. Connection idle 60 giây → gửi keepalive packet
2. Không nhận được response → retry sau 10 giây
3. Thất bại 6 lần (60 giây total) → đóng connection
4. **Total timeout**: 60s idle + (10s × 6) = 120 giây

**Trước đây**: 7200s + (75s × 9) = 2+ giờ → quá lâu, connection bị firewall/router ngắt trước

---

## 🧪 TESTING

### 1. Kiểm Tra Cấu Hình PostgreSQL
```bash
# SSH vào server
ssh warehouse01

# Check settings
docker exec pg-dwh psql -U postgres -d postgres -c "
SELECT name, setting, unit
FROM pg_settings
WHERE name IN (
  'client_connection_check_interval',
  'work_mem',
  'max_connections'
);
"
```

**Expected output**:
```
client_connection_check_interval | 10000  | ms
work_mem                        | 65536  | kB
max_connections                 | 300    |
```

### 2. Kiểm Tra System TCP Keepalive
```bash
sysctl net.ipv4.tcp_keepalive_time net.ipv4.tcp_keepalive_intvl net.ipv4.tcp_keepalive_probes
```

**Expected output**:
```
net.ipv4.tcp_keepalive_time = 60
net.ipv4.tcp_keepalive_intvl = 10
net.ipv4.tcp_keepalive_probes = 6
```

### 3. Test Power BI Refresh

#### Bước 1: Mở Power BI Desktop hoặc Power BI Service
- Chọn dataset cần refresh
- Click **Refresh Now**

#### Bước 2: Monitor PostgreSQL Logs
```bash
# Xem real-time logs
docker logs -f pg-dwh

# Tìm timeout errors
docker logs pg-dwh --since 10m | grep -i "timeout\|disconnect"
```

#### Bước 3: Check Active Connections
```bash
docker exec pg-dwh psql -U postgres -d postgres -c "
SELECT
  pid,
  usename,
  application_name,
  client_addr,
  state,
  now() - query_start as duration,
  LEFT(query, 60) as query
FROM pg_stat_activity
WHERE datname = 'postgres'
  AND state != 'idle'
ORDER BY query_start;
"
```

---

## 📊 EXPECTED RESULTS

### ✅ Sau Khi Fix

1. **Power BI Refresh**: Thành công, không còn "Exception while reading from stream"
2. **PostgreSQL Logs**: Không còn "Connection timed out"
3. **Data Transfer**: Ổn định ngay cả với datasets lớn (>1GB)

### Thời gian refresh:
- Small datasets (<100MB): 1-5 phút
- Medium datasets (100MB-1GB): 5-15 phút
- Large datasets (>1GB): 15-60 phút

---

## 🔍 MONITORING

### Commands Hữu Ích

#### 1. Check Connection Timeouts
```bash
# Đếm timeout errors trong 1 giờ qua
docker logs pg-dwh --since 1h 2>&1 | grep -c "Connection timed out"

# Xem chi tiết
docker logs pg-dwh --since 1h 2>&1 | grep "Connection timed out"
```

#### 2. Monitor Active Queries
```bash
watch -n 5 "docker exec pg-dwh psql -U postgres -d postgres -c '
SELECT pid, usename, application_name, state,
       now() - query_start as duration
FROM pg_stat_activity
WHERE datname = '\''postgres'\'' AND state != '\''idle'\'';
'"
```

#### 3. Check Connection Count
```bash
docker exec pg-dwh psql -U postgres -d postgres -c "
SELECT count(*), state
FROM pg_stat_activity
WHERE datname = 'postgres'
GROUP BY state;
"
```

---

## ⚠️ TROUBLESHOOTING

### Nếu Vẫn Bị Timeout

#### 1. Kiểm tra Power BI Gateway
- Gateway có đang chạy không?
- Gateway có kết nối được đến 172.17.90.120:5432 không?
- Credentials có đúng không?

#### 2. Kiểm tra Network
```bash
# Test từ máy Power BI Gateway
Test-NetConnection -ComputerName 172.17.90.120 -Port 5432

# Hoặc dùng telnet
telnet 172.17.90.120 5432
```

#### 3. Tăng Timeout Thêm (Nếu Dataset Rất Lớn)
```bash
# Increase work_mem more
docker exec pg-dwh psql -U postgres -d postgres -c "ALTER SYSTEM SET work_mem = '128MB';"

# Increase shared_buffers (requires restart)
docker exec pg-dwh psql -U postgres -d postgres -c "ALTER SYSTEM SET shared_buffers = '2GB';"
docker restart pg-dwh
```

#### 4. Kiểm tra Query Performance
```sql
-- Find slow queries
SELECT
  pid,
  now() - query_start as duration,
  state,
  query
FROM pg_stat_activity
WHERE state != 'idle'
  AND now() - query_start > interval '30 seconds'
ORDER BY duration DESC;
```

---

## 📝 Container Info

- **Container Name**: `pg-dwh`
- **PostgreSQL Version**: 17.6
- **Port**: 5432 (host) → 5432 (container)
- **Data Location**: `/data/postgresql` (host)
- **Max Connections**: 300

---

## 🔗 Related Files

- **Documentation**: `E2E_DATA_PLATFORM_DOCUMENTATION.md`
- **Airflow Troubleshooting**: `AIRFLOW_TROUBLESHOOTING.md`
- **Config Location**: `/data/postgresql/postgresql.conf`
- **Auto Config**: `/data/postgresql/postgresql.auto.conf`

---

## 📅 Change Log

**2026-02-06**:
- Fixed "Exception while reading from stream" error
- Enabled client_connection_check_interval (10s)
- Increased work_mem from 32MB to 64MB
- Set system TCP keepalive: 60s idle, 10s interval, 6 probes
- Saved TCP keepalive to /etc/sysctl.conf for persistence
