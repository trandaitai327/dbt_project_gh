#!/usr/bin/env python3
"""
Script để kiểm tra cấu hình Telegram notification
"""

import sys

print("=" * 70)
print("🔍 KIỂM TRA CẤU HÌNH TELEGRAM NOTIFICATION")
print("=" * 70)
print()

# Expected values
PRIVATE_CHAT_ID = "6354026436"
GROUP_CHAT_ID = "-5130428131"
GROUP_NAME = "Sevago Data Pipeline Operation"

print("📋 Thông tin Chat IDs:")
print(f"   Private Chat ID: {PRIVATE_CHAT_ID} (Chat riêng với bot)")
print(f"   Group Chat ID: {GROUP_CHAT_ID} ({GROUP_NAME})")
print()

print("=" * 70)
print("⚙️  CẤU HÌNH TRONG AIRFLOW")
print("=" * 70)
print()
print("Để gửi notification vào GROUP, cần set trong Airflow Variables:")
print()
print("1. Vào Airflow UI → Admin → Variables")
print()
print("2. Tìm hoặc tạo Variable:")
print("   Key: TELEGRAM_CHAT_ID")
print("   Value: -5130428131")
print()
print("3. Lưu ý:")
print("   ✅ Group Chat ID phải là số ÂM (bắt đầu bằng dấu -)")
print("   ❌ Nếu dùng Private Chat ID (số dương), notification sẽ gửi vào chat riêng")
print()
print("=" * 70)
print("🧪 TEST NOTIFICATION")
print("=" * 70)
print()
print("Sau khi set TELEGRAM_CHAT_ID = -5130428131, test bằng:")
print()
print("  python3 scripts/quick_test_telegram.py -5130428131 'Test message'")
print()
print("=" * 70)
print("🔍 KIỂM TRA LOGS")
print("=" * 70)
print()
print("Khi DAG chạy, kiểm tra logs để xem chat_id nào đang được dùng:")
print()
print("  - Tìm dòng: 'Telegram notification target: GROUP chat (ID: -5130428131)'")
print("  - Nếu thấy 'PRIVATE chat' → Cần update TELEGRAM_CHAT_ID")
print()
print("=" * 70)

