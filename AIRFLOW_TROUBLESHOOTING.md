# Airflow Troubleshooting & Prevention Guide

## 🚨 Vấn Đề: Workers Bị Killed (Out of Memory)

### Triệu Chứng
```
ERROR: Worker (pid:XXXX) was sent SIGKILL! Perhaps out of memory?
ERROR: Some workers seem to have died and gunicorn did not restart them as expected
```

### Nguyên Nhân
1. Quá nhiều workers chạy đồng thời (default: 4)
2. Worker timeout quá ngắn (default: 120s)
3. Memory leak trong DAG hoặc operators
4. Queries/tasks quá lớn xử lý trong webserver

---

## ✅ GIẢI PHÁP ĐÃ ÁP DỤNG

### 1. Cấu Hình Tối Ưu (airflow.env)
```bash
# Giảm workers
AIRFLOW__WEBSERVER__WORKERS=2

# Tăng timeout
AIRFLOW__WEBSERVER__WEB_SERVER_WORKER_TIMEOUT=300

# Auto-refresh workers
AIRFLOW__WEBSERVER__WORKER_REFRESH_INTERVAL=1800
AIRFLOW__WEBSERVER__WORKER_REFRESH_BATCH_SIZE=1

# Gunicorn optimization
GUNICORN_CMD_ARGS=--max-requests 1000 --max-requests-jitter 50 --preload
```

### 2. Apply Configuration
```bash
cd /data/devops/e2e-data-platform
docker-compose up -d --force-recreate airflow-webserver
```

---

## 🔍 MONITORING

### Check Webserver Health
```bash
# Health check
curl http://localhost:7000/health

# Check worker status
docker logs e2e-data-platform-airflow-webserver-1 --tail 50 | grep -i "worker\|error"

# Check memory usage
docker stats e2e-data-platform-airflow-webserver-1 --no-stream
```

### Monitor Worker Kills
```bash
# Count workers killed in last hour
docker logs e2e-data-platform-airflow-webserver-1 --since 1h 2>&1 | grep -c "SIGKILL"

# See when workers were killed
docker logs e2e-data-platform-airflow-webserver-1 --since 1h 2>&1 | grep "SIGKILL"
```

---

## 🛠️ QUICK FIXES

### 1. Restart Webserver
```bash
docker restart e2e-data-platform-airflow-webserver-1
```

### 2. Force Recreate (Apply New Config)
```bash
cd /data/devops/e2e-data-platform
docker-compose up -d --force-recreate airflow-webserver
```

### 3. Emergency: Reduce Workers to 1
```bash
# Edit airflow.env
AIRFLOW__WEBSERVER__WORKERS=1

# Restart
docker-compose up -d --force-recreate airflow-webserver
```

---

## 📊 BEST PRACTICES

### 1. Worker Configuration Rules
| Users | Workers | Memory | Recommendation |
|-------|---------|--------|----------------|
| 1-5   | 1-2     | 512MB/worker | Small team |
| 5-20  | 2-4     | 1GB/worker | Medium team |
| 20+   | 4-8     | 2GB/worker | Large team |

### 2. Memory Management
```yaml
# Add to docker-compose.yml
airflow-webserver:
  deploy:
    resources:
      limits:
        memory: 4G
      reservations:
        memory: 2G
```

### 3. Periodic Restart (Prevent Memory Leak)
```bash
# Crontab: Restart webserver daily at 3 AM
0 3 * * * cd /data/devops/e2e-data-platform && docker-compose restart airflow-webserver
```

---

## 🚀 ADVANCED OPTIMIZATION

### 1. Use Async Workers (Faster)
```bash
AIRFLOW__WEBSERVER__WORKER_CLASS=gevent
AIRFLOW__WEBSERVER__WORKERS=2
```

### 2. Enable Rate Limiting
```python
# webserver_config.py
RATELIMIT_ENABLED = True
RATELIMIT_STORAGE_URI = "redis://redis:6379/1"
```

### 3. Offload Heavy Tasks
- Không xử lý data transformation trong DAG code
- Dùng operators thay vì Python functions
- Move complex logic to Spark/DBT

---

## 📞 TROUBLESHOOTING CHECKLIST

- [ ] Check webserver logs: `docker logs e2e-data-platform-airflow-webserver-1`
- [ ] Check system memory: `free -h`
- [ ] Check worker count: `ps aux | grep gunicorn`
- [ ] Verify config: `docker exec ... printenv | grep WEBSERVER`
- [ ] Test health endpoint: `curl http://localhost:7000/health`
- [ ] Check recent kills: `docker logs ... | grep SIGKILL`
- [ ] Restart if needed: `docker restart ...`

---

## 📝 Change Log

**2026-02-06**:
- Reduced workers from 4 to 2
- Increased timeout from 120s to 300s
- Added worker auto-refresh every 30min
- Added max-requests limit (1000)

---

## 🔗 Related Documentation

- E2E_DATA_PLATFORM_DOCUMENTATION.md
- Docker Compose: /data/devops/e2e-data-platform/docker-compose.yml
- Airflow Config: /data/devops/e2e-data-platform/containers/airflow/airflow.env
- Monitoring Script: monitor_airflow.sh
