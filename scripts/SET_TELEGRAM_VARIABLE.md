# Hướng dẫn Set Telegram Chat ID trong Airflow

## Vấn đề: Key đã tồn tại

Nếu `TELEGRAM_CHAT_ID` đã tồn tại trong Airflow Variables, bạn có 2 lựa chọn:

## Cách 1: Update Variable hiện có (Khuyến nghị)

1. Vào **Airflow UI** → **Admin** → **Variables**
2. Tìm variable `TELEGRAM_CHAT_ID` trong danh sách
3. Click vào variable đó để **Edit**
4. Thay đổi **Value** từ private chat ID (số dương) thành group chat ID (số âm):
   - **Old Value**: `6354026436` (private chat)
   - **New Value**: `-5130428131` (group chat)
5. Click **Save**

## Cách 2: Tạo Variable mới (Nếu không muốn edit)

Code đã được cập nhật để hỗ trợ cả 2 keys:

1. Vào **Airflow UI** → **Admin** → **Variables**
2. Click **+** để thêm Variable mới
3. Tạo variable:
   - **Key**: `TELEGRAM_GROUP_CHAT_ID`
   - **Value**: `-5130428131`
4. Click **Save**

**Lưu ý**: Code sẽ ưu tiên `TELEGRAM_GROUP_CHAT_ID` trước, nếu không có thì mới dùng `TELEGRAM_CHAT_ID`.

## Kiểm tra sau khi set

Sau khi set xong, kiểm tra logs khi DAG chạy:

1. Vào DAG run → Xem logs
2. Tìm dòng: `Telegram notification target: GROUP chat (ID: -5130428131)`
3. Nếu thấy `PRIVATE chat` → Variable chưa được set đúng

## Test notification

```bash
python3 scripts/quick_test_telegram.py -5130428131 "Test notification vào group"
```

## Tóm tắt

| Key | Value | Mục đích |
|-----|-------|----------|
| `TELEGRAM_GROUP_CHAT_ID` | `-5130428131` | Group chat (ưu tiên) |
| `TELEGRAM_CHAT_ID` | `-5130428131` | Group chat (fallback) |
| `TELEGRAM_CHAT_ID` | `6354026436` | Private chat (không dùng cho group) |

**Khuyến nghị**: Dùng `TELEGRAM_GROUP_CHAT_ID` để rõ ràng hơn.

