# Phân tích: dbt run treo tại khsx_fact_bag_process

| Thông tin | Chi tiết |
|-----------|----------|
| **Mã tham chiếu** | Không tạo INC (chưa xác định downtime) |
| **Thời gian quan sát** | 2026-03-17 ~02:25 UTC (Run scheduled__2026-03-17T02:25:00+00:00) |
| **DAG** | flow_khsx_compose |
| **Model dbt** | khsx_fact_bag_process |
| **PostgreSQL wait event** | `IO / DataFileRead` |

---

## 1. Hiện trạng quan sát được

### 1.1 pg_stat_activity khi treo

```text
pid: 154204
usename: postgres
application_name: dbt
wait_event_type: IO
wait_event: DataFileRead
```

### 1.2 Query đang chạy (bị truncate trong pg_stat_activity)

```sql
DELETE FROM "postgres"."core"."khsx_fact_bag_process"
USING "khsx_fact_bag_process__dbt_tmp035937057575"
WHERE (
    "khsx_fact_bag_process__dbt_tmp035937057575".bag_number = "postgres"."core"."khsx_fact_bag_process".bag_number
    AND "khsx_fact_bag_process__dbt_tmp035937057575".bag_line = "postgres"."core"."khsx_fact_bag_process".bag_line
);

INSERT INTO "postgres"."core"."khsx_fact_bag_process" (...);
```

Đây là bước **merge** của dbt incremental (chiến lược `delete` + `insert` cho PostgreSQL khi có `unique_key`).

---

## 2. Nguyên nhân gốc rễ

### 2.1 Model không có incremental filter

File `khsx_fact_bag_process.sql` **không có** `{% if is_incremental() %}`:

```sql
FROM {{ ref('khsx_stg_baghistory') }}
```

Mỗi lần chạy, model:

1. Đọc **toàn bộ** `khsx_stg_baghistory` (4 năm: BagHistory, BagHistory2026, 2025, 2024)
2. Tạo tmp table rất lớn
3. Thực hiện `DELETE ... USING tmp` — join toàn bộ target với tmp trên `(bag_number, bag_line)`

### 2.2 Luồng dữ liệu và volume

| Bước | Mô tả | Ước lượng volume |
|------|-------|------------------|
| khsx_stg_baghistory | UNION ALL 4 bảng BagHistory 2024–2026 | Hàng triệu rows (nhiều WC visit per bag) |
| khsx_fact_bag_process | JOIN thêm khsx_dim_employee | Tương đương staging |
| Tmp table | Toàn bộ kết quả CTE | Cùng size |
| DELETE USING | Target (rất lớn) ⋈ tmp (rất lớn) | Full scan / Nested loop rất nặng |

### 2.3 Tại sao IO DataFileRead?

- `DataFileRead` = PostgreSQL đang đọc từ disk (I/O bound).
- DELETE với USING thực chất là **semi-join**: mỗi row target phải so khớp với tmp.
- Với 2 bảng rất lớn, planner có thể:
  - Hash join → đọc nhiều disk
  - Nested loop + index → nhiều random I/O
- Workload tạo ra rất nhiều I/O trên pg-dwh.

### 2.4 Liên quan INC-20260309-001 (pg-dwh OOM)

- pg-dwh từng bị OOM với 4 GB limit.
- Hiện có thể đã tăng lên 8 GB, nhưng:
  - Full refresh mỗi lần + DELETE USING lớn vẫn tiêu tốn nhiều `work_mem` và I/O.
  - Tăng rủi ro chậm/treo hoặc OOM khi data tiếp tục lớn.

---

## 3. Khuyến nghị khắc phục

### 3.1 Thêm incremental filter (ưu tiên cao)

Chỉ xử lý dữ liệu mới trong incremental run, tương tự `khsx_stg_baghistory`:

```sql
FROM {{ ref('khsx_stg_baghistory') }}
{% if is_incremental() %}
WHERE date_in >= (
    SELECT COALESCE(MAX(date_in), '1900-01-01'::DATE) - INTERVAL '3 days'
    FROM {{ this }}
)
{% endif %}
```

- Giảm đáng kể số row trong tmp và trong DELETE.
- Tránh late-arriving data bằng cách trừ 3 ngày như staging.

### 3.2 Composite unique index

Đảm bảo có index cho join DELETE:

```sql
CREATE INDEX IF NOT EXISTS idx_khsx_fact_bag_process_bag_line
ON core.khsx_fact_bag_process (bag_number, bag_line);
```

Config trong model đã có `bag_number`, nhưng cần kiểm tra index composite `(bag_number, bag_line)` cho đúng unique_key.

### 3.3 Kiểm tra chiến lược incremental

- Có thể thử `incremental_strategy: "append_only"` nếu logic nghiệp vụ cho phép (chỉ thêm, không xóa/update), nhưng cần xem lại yêu cầu upsert.
- Giữ `delete`+`insert` nếu cần upsert; quan trọng là **giảm volume** bằng incremental filter.

### 3.4 Theo dõi pg-dwh

- Theo dõi `pg_stat_activity` khi chạy model.
- Kiểm tra `work_mem`, `shared_buffers` và memory limit container.

---

## 4. Action items

| # | Hành động | Người phụ trách | Ưu tiên |
|---|-----------|-----------------|---------|
| 1 | Thêm `{% if is_incremental() %}` filter vào khsx_fact_bag_process | Dev/DevOps | P0 |
| 2 | Tạo index composite (bag_number, bag_line) nếu chưa có | DevOps | P1 |
| 3 | Cân nhắc ghi incident chính thức nếu xác nhận downtime | Team | P2 |
| 4 | Xem xét partition theo date_in nếu data tiếp tục tăng mạnh | Data Engineer | P3 |

---

## 5. Tài liệu tham khảo

- `dbt_project/models/marts/khsx_fact_bag_process.sql`
- `dbt_project/models/staging/khsx_stg_baghistory.sql` (có incremental filter mẫu)
- `docs/incidents/INC-20260309-001_pg-dwh-oom-mat-container.md`
- dbt incremental: `delete` + `insert` cho PostgreSQL với `unique_key`
