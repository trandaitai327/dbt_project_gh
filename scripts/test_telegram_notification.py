#!/usr/bin/env python3
"""
Script helper để:
1. Lấy Chat ID từ Telegram bot
2. Test gửi notification
3. Set Chat ID vào Airflow Variables (nếu cần)
"""

import requests
import json
import sys
import os

# Telegram Bot Configuration
BOT_TOKEN = "8564597038:AAG4BU61yo30yHOH4WL9cep5TzLlwLxUEsY"
BOT_USERNAME = "power_bi_refresh_bot"
BOT_URL = f"https://t.me/{BOT_USERNAME}"

def get_chat_id():
    """Lấy Chat ID từ bot updates"""
    get_updates_url = f"https://api.telegram.org/bot{BOT_TOKEN}/getUpdates"
    
    print("=" * 70)
    print("📱 LẤY TELEGRAM CHAT ID")
    print("=" * 70)
    print(f"\nBước 1: Mở Telegram và gửi message cho bot:")
    print(f"   👉 {BOT_URL}")
    print(f"\n   Gửi bất kỳ message nào (ví dụ: /start hoặc 'Hello')")
    print("\nBước 2: Sau khi gửi message, nhấn Enter để tiếp tục...")
    input()
    
    try:
        print("\nĐang lấy updates từ bot...")
        response = requests.get(get_updates_url, timeout=15)
        response.raise_for_status()
        data = response.json()
        
        if data.get("ok") and data.get("result"):
            updates = data["result"]
            if updates:
                print(f"\n✅ Tìm thấy {len(updates)} message(s):\n")
                
                # Lấy chat ID từ message mới nhất
                latest_update = updates[-1]
                if "message" in latest_update:
                    msg = latest_update["message"]
                    chat = msg.get("chat", {})
                    chat_id = chat.get("id")
                    chat_type = chat.get("type")
                    chat_name = chat.get("title") or chat.get("first_name") or chat.get("username", "N/A")
                    
                    print(f"📨 Message mới nhất:")
                    print(f"   Chat ID: {chat_id}")
                    print(f"   Loại: {chat_type}")
                    print(f"   Tên: {chat_name}")
                    print(f"   Nội dung: {msg.get('text', 'N/A')[:100]}")
                    print()
                    
                    if chat_id:
                        print("=" * 70)
                        print(f"✅ CHAT ID CỦA BẠN: {chat_id}")
                        print("=" * 70)
                        return chat_id
                else:
                    print("❌ Không tìm thấy message trong updates")
            else:
                print("❌ Chưa có message nào từ bot.")
                print(f"\nVui lòng:")
                print(f"1. Mở Telegram: {BOT_URL}")
                print(f"2. Gửi bất kỳ message nào cho bot")
                print(f"3. Chạy lại script này")
                return None
        else:
            print("❌ Không thể lấy updates")
            print(f"Response: {json.dumps(data, indent=2)}")
            return None
            
    except Exception as e:
        print(f"❌ Lỗi khi lấy Chat ID: {str(e)}")
        return None


def test_send_message(chat_id, test_message="🧪 Test notification từ Airflow pipeline"):
    """Test gửi message đến Telegram"""
    send_url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    
    payload = {
        "chat_id": chat_id,
        "text": test_message,
        "parse_mode": "HTML"
    }
    
    print("\n" + "=" * 70)
    print("🧪 TEST GỬI NOTIFICATION")
    print("=" * 70)
    print(f"\nĐang gửi test message đến Chat ID: {chat_id}...")
    
    try:
        response = requests.post(send_url, json=payload, timeout=15)
        response.raise_for_status()
        result = response.json()
        
        if result.get("ok"):
            print("✅ Gửi message thành công!")
            print(f"   Message ID: {result.get('result', {}).get('message_id')}")
            print(f"\n📱 Kiểm tra Telegram để xem message test")
            return True
        else:
            print(f"❌ Gửi message thất bại:")
            print(f"   {json.dumps(result, indent=2)}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Lỗi khi gửi message: {str(e)}")
        return False


def show_airflow_setup(chat_id):
    """Hiển thị hướng dẫn set Chat ID trong Airflow"""
    print("\n" + "=" * 70)
    print("⚙️  CẤU HÌNH AIRFLOW")
    print("=" * 70)
    print(f"\nĐể sử dụng Telegram notification trong Airflow:")
    print(f"\n1. Vào Airflow UI → Admin → Variables")
    print(f"\n2. Thêm Variable:")
    print(f"   Key: TELEGRAM_CHAT_ID")
    print(f"   Value: {chat_id}")
    print(f"\n3. (Tùy chọn) Nếu muốn override bot token:")
    print(f"   Key: TELEGRAM_BOT_TOKEN")
    print(f"   Value: {BOT_TOKEN}")
    print(f"\n4. Sau khi set, DAG sẽ tự động gửi notification khi:")
    print(f"   ✅ Pipeline thành công")
    print(f"   ❌ Pipeline thất bại")
    print()


def main():
    """Main function"""
    print("\n" + "=" * 70)
    print("🤖 TELEGRAM NOTIFICATION HELPER")
    print("=" * 70)
    print(f"\nBot: @{BOT_USERNAME}")
    print(f"URL: {BOT_URL}\n")
    
    # Step 1: Get Chat ID
    chat_id = get_chat_id()
    
    if not chat_id:
        print("\n❌ Không thể lấy Chat ID. Vui lòng thử lại.")
        sys.exit(1)
    
    # Step 2: Test send message
    print("\n" + "-" * 70)
    test_ok = test_send_message(chat_id)
    
    if test_ok:
        # Step 3: Show Airflow setup instructions
        show_airflow_setup(chat_id)
        
        print("=" * 70)
        print("✅ HOÀN TẤT!")
        print("=" * 70)
        print(f"\nChat ID: {chat_id}")
        print("Notification đã sẵn sàng sử dụng!")
        print("\nBước tiếp theo: Set TELEGRAM_CHAT_ID trong Airflow Variables")
        print()
    else:
        print("\n❌ Test notification thất bại. Vui lòng kiểm tra lại.")
        sys.exit(1)


if __name__ == "__main__":
    main()

