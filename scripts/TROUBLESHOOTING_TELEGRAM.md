# Troubleshooting Telegram Notifications

## Vấn đề: Notification không gửi khi task fail

### Nguyên nhân và giải pháp

#### 1. Kiểm tra TELEGRAM_CHAT_ID đã được set chưa

```bash
# Vào Airflow UI → Admin → Variables
# Kiểm tra có Variable: TELEGRAM_CHAT_ID = -5130428131
```

**Nếu chưa có:**
- Thêm Variable: `TELEGRAM_CHAT_ID` = `-5130428131`

#### 2. Kiểm tra bot đã được add vào group chưa

- Mở group: https://t.me/+jSKc8rgfdJtjYTc9
- Kiểm tra bot `@power_bi_refresh_bot` có trong danh sách members không
- Nếu chưa có, add bot vào group

#### 3. Kiểm tra logs trong Airflow

Khi task fail, kiểm tra logs để xem có message:
- `"Sending Telegram notification (failure)..."`
- `"Telegram notification sent successfully (failure)"`
- Hoặc `"Failed to send Telegram notification: ..."`

**Cách xem logs:**
1. Vào Airflow UI → DAG Runs
2. Click vào DAG run bị fail
3. Click vào task bị fail
4. Xem Logs tab

#### 4. Test notification thủ công

```bash
# Test gửi notification failure format
python3 scripts/quick_test_telegram.py -5130428131 "❌ Test failure notification"
```

#### 5. Kiểm tra firewall

```bash
# Test kết nối đến Telegram API
curl -v --connect-timeout 15 https://api.telegram.org/bot8564597038:AAG4BU61yo30yHOH4WL9cep5TzLlwLxUEsY/getMe
```

Nếu timeout → Cần whitelist `api.telegram.org` trong firewall

## Các loại notification

### 1. DAG Success Notification
- **Trigger**: Khi tất cả tasks trong DAG chạy thành công
- **Callback**: `on_success_callback` ở DAG level
- **Status**: ✅ THÀNH CÔNG

### 2. Task Failure Notification
- **Trigger**: Khi bất kỳ task nào fail
- **Callback**: `on_failure_callback` trong `default_args` (apply cho tất cả tasks)
- **Status**: ❌ THẤT BẠI
- **Thông tin**: Failed Task name, Error message

### 3. DAG Failure Notification
- **Trigger**: Khi toàn bộ DAG run fail (không có task nào chạy được)
- **Callback**: `on_failure_callback` ở DAG level
- **Status**: ❌ THẤT BẠI

## Debug checklist

- [ ] `TELEGRAM_CHAT_ID` đã được set trong Airflow Variables
- [ ] Bot đã được add vào group Telegram
- [ ] Firewall đã whitelist `api.telegram.org`
- [ ] Test notification thủ công thành công
- [ ] Kiểm tra logs trong Airflow không có lỗi
- [ ] Code DAG đã có `default_args` với `on_failure_callback`

## Common Issues

### Issue 1: Notification chỉ gửi khi DAG success, không gửi khi task fail

**Nguyên nhân**: `on_failure_callback` chỉ được set ở DAG level, không có ở task level

**Giải pháp**: Đã thêm `default_args` với `on_failure_callback` để apply cho tất cả tasks

### Issue 2: Nhận được nhiều notifications khi nhiều tasks fail

**Nguyên nhân**: Mỗi task fail sẽ trigger một notification

**Giải pháp**: Đây là behavior mong muốn - mỗi task fail sẽ gửi notification riêng để dễ debug

### Issue 3: Error message hiển thị "Unknown error"

**Nguyên nhân**: Không lấy được exception từ context

**Giải pháp**: Code đã được cải thiện để lấy error từ nhiều nguồn:
- `context['exception']`
- `task_instance.exception`
- Task logs (last 20 lines)

## Test Commands

```bash
# 1. Test lấy Chat ID
python3 scripts/test_telegram_notification.py

# 2. Test gửi notification
python3 scripts/quick_test_telegram.py -5130428131 "Test message"

# 3. Test kết nối API
curl https://api.telegram.org/bot8564597038:AAG4BU61yo30yHOH4WL9cep5TzLlwLxUEsY/getMe
```

## Liên hệ

Nếu vẫn gặp vấn đề sau khi thử các bước trên, kiểm tra:
1. Airflow logs chi tiết
2. Telegram bot có bị block không
3. Network connectivity đến `api.telegram.org`

