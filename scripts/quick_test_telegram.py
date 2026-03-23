#!/usr/bin/env python3
"""
Quick test script để gửi test notification đến Telegram
Usage: python3 quick_test_telegram.py <CHAT_ID> [message]
"""

import os
import requests
import json
import sys

BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")

def send_test_message(chat_id, message="🧪 Test notification từ Airflow pipeline"):
    """Gửi test message"""
    send_url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    
    payload = {
        "chat_id": chat_id,
        "text": message,
        "parse_mode": "HTML"
    }
    
    try:
        response = requests.post(send_url, json=payload, timeout=15)
        response.raise_for_status()
        result = response.json()
        
        if result.get("ok"):
            print(f"✅ Gửi thành công đến Chat ID: {chat_id}")
            print(f"📱 Kiểm tra Telegram để xem message")
            return True
        else:
            print(f"❌ Lỗi: {json.dumps(result, indent=2)}")
            return False
            
    except Exception as e:
        print(f"❌ Lỗi: {str(e)}")
        return False

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 quick_test_telegram.py <CHAT_ID> [message]")
        print("\nVí dụ:")
        print("  python3 quick_test_telegram.py 123456789")
        print("  python3 quick_test_telegram.py 123456789 'Test message'")
        sys.exit(1)
    
    chat_id = sys.argv[1]
    message = sys.argv[2] if len(sys.argv) > 2 else "🧪 Test notification từ Airflow pipeline"
    
    send_test_message(chat_id, message)

