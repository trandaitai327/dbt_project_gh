# Nhật ký sự cố vận hành — E2E Data Platform

Thư mục này ghi chép lại tất cả sự cố phát sinh trong quá trình vận hành hệ thống.

## Quy ước đặt tên file

```
INC-YYYYMMDD-NNN_<tên-ngắn>.md
```

- `YYYYMMDD` — ngày phát hiện sự cố
- `NNN` — số thứ tự trong ngày (001, 002, ...)
- `<tên-ngắn>` — mô tả ngắn gọn, dùng dấu gạch ngang

Ví dụ: `INC-20260309-001_pg-dwh-oom-mat-container.md`

## Mức độ nghiêm trọng (Severity)

| Mức | Ý nghĩa |
|-----|---------|
| **P1 — Critical** | Hệ thống ngừng hoạt động, ảnh hưởng toàn bộ pipeline |
| **P2 — Major** | Một thành phần chính bị lỗi, dữ liệu bị trễ hoặc thiếu |
| **P3 — Minor** | Lỗi nhỏ, không ảnh hưởng đến output cuối |
| **P4 — Info** | Cảnh báo, ghi nhận để theo dõi |

## Danh sách sự cố

| Mã sự cố | Ngày | Severity | Mô tả | Trạng thái |
|-----------|------|----------|-------|------------|
| [INC-20260309-001](INC-20260309-001_pg-dwh-oom-mat-container.md) | 2026-03-09 | P1 | pg-dwh OOM → mất container sau Docker restart | Đã xử lý |
| [INC-20260309-002](INC-20260309-002_airbyte-sync-queued-insufficient-cpu.md) | 2026-03-09 | P2 | Airbyte sync queued do pod không schedule được vì `Insufficient cpu` | Đã xử lý |