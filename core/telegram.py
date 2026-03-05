# core/telegram.py
import requests
from django.conf import settings

def send_telegram_message(message):
    """
    Telegram bot orqali xabar yuborish
    """
    TOKEN = "7027391953:AAHc5B_8jUOoP-2wX5Lq4WlkWhaGlcP2z_A"  # TOKENNI TO'G'RILA
    CHAT_ID = "639790629"  # CHAT ID NI TO'G'RILA
    
    if not TOKEN or not CHAT_ID:
        print("Telegram token yoki chat ID sozlanmagan")
        return
    
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    data = {
        "chat_id": CHAT_ID, 
        "text": message, 
        "parse_mode": "HTML"
    }
    
    try:
        response = requests.post(url, data=data)
        print(f"📨 Telegramga yuborilmoqda...")
        print(f"Telegram javobi: {response.status_code} {response.text}")
        if response.status_code == 200:
            print("✅ Telegram xabar yuborildi!")
        else:
            print(f"❌ Telegram xatolik: {response.status_code}")
    except Exception as e:
        print(f"❌ Telegram xatolik: {e}")