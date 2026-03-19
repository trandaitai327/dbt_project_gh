# Telegram Notification Setup Guide

## Tổng quan

DAG `flow_productivity` đã được tích hợp Telegram notification để gửi thông báo khi pipeline thành công hoặc thất bại.

## Yêu cầu

✅ **Đã hoàn thành:**
- Whitelist `api.telegram.org` trong firewall (port 443, HTTPS)
- Bot Telegram đã được tạo: `@power_bi_refresh_bot`
- Code notification đã được tích hợp vào DAG

## Các bước setup

### Bước 1: Lấy Chat ID

Có 2 cách:

#### Cách 1: Sử dụng script helper (Khuyến nghị)

```bash
cd /home/devops/e2e-data-platform
python3 scripts/test_telegram_notification.py
```

Script sẽ hướng dẫn bạn:
1. Gửi message cho bot
2. Lấy Chat ID tự động
3. Test gửi notification
4. Hiển thị hướng dẫn set trong Airflow

#### Cách 2: Lấy Chat ID thủ công

1. Mở Telegram và tìm bot: [@power_bi_refresh_bot](https://t.me/power_bi_refresh_bot)
2. Gửi bất kỳ message nào (ví dụ: `/start` hoặc "Hello")
3. Truy cập URL sau để lấy Chat ID:
   ```
   https://api.telegram.org/bot8564597038:AAG4BU61yo30yHOH4WL9cep5TzLlwLxUEsY/getUpdates
   ```
4. Tìm `"chat":{"id": YOUR_CHAT_ID}` trong response JSON
5. Copy Chat ID (số nguyên, có thể âm)

### Bước 2: Set Chat ID trong Airflow

1. Vào **Airflow UI** → **Admin** → **Variables**
2. Click **+** để thêm Variable mới:
   - **Key**: `TELEGRAM_CHAT_ID`
   - **Value**: `<YOUR_CHAT_ID>` (ví dụ: `123456789`)
3. Click **Save**

### Bước 3: (Tùy chọn) Test notification

Sử dụng script test nhanh:

```bash
python3 scripts/quick_test_telegram.py <YOUR_CHAT_ID>
```

Hoặc với message tùy chỉnh:

```bash
python3 scripts/quick_test_telegram.py <YOUR_CHAT_ID> "Test message"
```

## Kiểm tra hoạt động

Sau khi setup xong:

1. **Trigger DAG** `flow_productivity` trong Airflow
2. **Chờ DAG chạy xong** (thành công hoặc thất bại)
3. **Kiểm tra Telegram** để xem notification

### Notification khi thành công:
```
✅ Pipeline THÀNH CÔNG

DAG: flow_productivity
Execution Date: 2026-02-02 06:00:00 UTC
Status: Tất cả tasks đã hoàn thành thành công

Pipeline đã chạy xong và Power BI dataset đã được refresh.
```

### Notification khi thất bại:
```
❌ Pipeline THẤT BẠI

DAG: flow_productivity
Execution Date: 2026-02-02 06:00:00 UTC
Failed Task: dbt_task
Error: [Error message]

Vui lòng kiểm tra logs trong Airflow để biết thêm chi tiết.
```

## Troubleshooting

### Không nhận được notification

1. **Kiểm tra Chat ID:**
   ```bash
   # Test gửi message
   python3 scripts/quick_test_telegram.py <YOUR_CHAT_ID>
   ```

2. **Kiểm tra Airflow Variables:**
   - Vào Airflow UI → Admin → Variables
   - Xác nhận `TELEGRAM_CHAT_ID` đã được set đúng

3. **Kiểm tra logs:**
   - Vào Airflow UI → DAG Runs → Xem logs của task
   - Tìm message "Telegram notification sent successfully" hoặc "Failed to send Telegram notification"

4. **Kiểm tra firewall:**
   ```bash
   # Test kết nối đến Telegram API
   curl -v --connect-timeout 15 https://api.telegram.org/bot8564597038:AAG4BU61yo30yHOH4WL9cep5TzLlwLxUEsY/getMe
   ```

### Lỗi "chat not found"

- Chat ID không đúng
- Chưa gửi message cho bot
- Bot đã bị block hoặc xóa

**Giải pháp:**
1. Gửi lại message cho bot: [@power_bi_refresh_bot](https://t.me/power_bi_refresh_bot)
2. Lấy lại Chat ID
3. Update Airflow Variable

### Lỗi timeout

- Firewall chưa whitelist `api.telegram.org`
- Network latency cao

**Giải pháp:**
1. Kiểm tra firewall đã whitelist chưa
2. Test kết nối: `curl https://api.telegram.org/bot8564597038:AAG4BU61yo30yHOH4WL9cep5TzLlwLxUEsY/getMe`

## Files liên quan

- **DAG**: `src/dags/flow_produtivity.py`
- **Helper script**: `scripts/test_telegram_notification.py`
- **Quick test**: `scripts/quick_test_telegram.py`
- **Firewall report**: `FIREWALL_ANALYSIS_REPORT.md`

## Thông tin Bot

- **Bot Username**: `@power_bi_refresh_bot`
- **Bot URL**: https://t.me/power_bi_refresh_bot
- **Bot Token**: `8564597038:AAG4BU61yo30yHOH4WL9cep5TzLlwLxUEsY` (có thể override bằng Variable `TELEGRAM_BOT_TOKEN`)

## Lưu ý

- Notification failure sẽ **KHÔNG** làm DAG fail (để tránh ảnh hưởng đến pipeline)
- Nếu không set `TELEGRAM_CHAT_ID`, notification sẽ bị skip và chỉ in warning trong logs
- Bot token có thể được override bằng Airflow Variable `TELEGRAM_BOT_TOKEN` nếu cần

