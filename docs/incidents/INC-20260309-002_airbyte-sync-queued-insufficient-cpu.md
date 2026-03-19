# INC-20260309-002: Airbyte sync bị queued do Kubernetes scheduler thiếu CPU khả dụng

| Thông tin | Chi tiết |
|-----------|----------|
| **Mã sự cố** | INC-20260309-002 |
| **Severity** | P2 — Major |
| **Thời gian phát hiện** | 2026-03-09 22:44 (UTC+7) |
| **Thời gian khắc phục** | 2026-03-09 22:52 (UTC+7) |
| **Thời gian downtime** | ~8 phút delay cho 1 sync job |
| **Thành phần bị ảnh hưởng** | Airbyte replication job `18515` (connection `a0eff37b-c29f-4394-a562-53b76e1a41b3`) |
| **Người xử lý** | DevOps team |

## 1. Mô tả sự cố

Một stream trong Airbyte connection bị hiển thị trạng thái `queued` dù host còn tài nguyên nhìn từ `docker stats`. Điều tra cho thấy pod replication đã được tạo nhưng bị kẹt ở scheduler của cluster `airbyte-abctl` trước khi được schedule và chạy.

## 2. Ảnh hưởng

- Một sync job bị trễ khởi chạy khoảng 7-8 phút.
- Dữ liệu không mất; job `replication-job-18515-attempt-0` kết thúc `Completed`.
- Có rủi ro tăng backlog nếu nhiều connection chạy đồng thời.

## 3. Timeline chi tiết

| Thời gian (UTC) | Sự kiện |
|------------------|---------|
| 2026-03-09 15:44 | Airbyte launcher qua các stage BUILD/CLAIM/LOAD_SHED/MUTEX/LAUNCH và tạo pod `replication-job-18515-attempt-0`. |
| 2026-03-09 15:44 -> 15:51 | Scheduler báo nhiều lần `0/1 nodes are available: 1 Insufficient cpu`. Pod chưa được gán node. |
| 2026-03-09 15:51 | Pod được scheduler gán vào node `airbyte-abctl-control-plane` và bắt đầu chạy. |
| 2026-03-09 15:51 | Các container `init`, `source`, `destination`, `orchestrator` hoàn tất; pod phase `Succeeded`. |

## 4. Nguyên nhân gốc (Root Cause)

Airbyte replication pod yêu cầu CPU tương đối cao ở mức pod (init request `2 CPU`, orchestrator request `2 CPU`, source request `1 CPU`, destination request `1 CPU`) nên trong một số thời điểm scheduler không tìm được CPU khả dụng trên node duy nhất của cụm Airbyte và giữ pod ở trạng thái chờ schedule (`queued` trong UI).

Lưu ý: `docker stats` trên host không phản ánh trực tiếp điều kiện schedule của Kubernetes pod tại thời điểm đó; scheduler quyết định theo resource request và allocatable/độ phân mảnh CPU của node.

## 5. Hướng xử lý

Đã xác nhận không phải lỗi mutex hoặc pod crash; job sau đó tự chạy thành công khi CPU khả dụng.

```bash
# 1) Kiểm tra pod state trong cluster Airbyte
docker exec airbyte-abctl-control-plane sh -lc 'kubectl get pods -A -o wide'

# 2) Bằng chứng scheduler không xếp được pod do CPU
docker exec airbyte-abctl-control-plane sh -lc 'kubectl -n airbyte-abctl describe pod replication-job-18515-attempt-0 | awk "/^Events:/,0"'

# 3) Kiểm tra cấu hình concurrency/worker hiện tại
docker exec airbyte-abctl-control-plane sh -lc 'kubectl -n airbyte-abctl get configmap airbyte-abctl-airbyte-env -o yaml | grep -E "MAX_SYNC_WORKERS|WORKLOAD_LAUNCHER_PARALLELISM"'
```

## 6. Kinh nghiệm rút ra (Lessons Learned)

- [x] Không suy luận trực tiếp từ `docker stats` host sang khả năng schedule pod trong K8s.
- [x] Cần theo dõi event `FailedScheduling` để phân biệt `queued` do resource với `queued` do mutex/concurrency logic.
- [x] Cần review lại default resource request của Airbyte connectors/orchestrator để phù hợp tải thực tế.

## 7. Action items

| Hành động | Người phụ trách | Hạn | Trạng thái |
|-----------|-----------------|-----|------------|
| Thu thập metric `FailedScheduling` cho namespace `airbyte-abctl` và cảnh báo khi vượt ngưỡng | DevOps | 2026-03-12 | Chưa làm |
| Rà soát/tinh chỉnh CPU request cho `REPLICATION_ORCHESTRATOR_*` và connector job defaults | DevOps | 2026-03-13 | Chưa làm |
| Đánh giá giảm `MAX_SYNC_WORKERS` từ 5 xuống mức phù hợp tải máy hiện tại (thử 2-3) | DevOps | 2026-03-13 | Chưa làm |
| Bổ sung runbook chẩn đoán trạng thái `queued` (check pod events, node allocatable, pending pods) | DevOps | 2026-03-12 | Chưa làm |
