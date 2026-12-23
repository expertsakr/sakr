import os
import requests
TOKEN = os.getenv("BOT_TOKEN")
CHANNEL_ID = os.getenv("CHANNEL_ID")
print("TOKEN len:", len(TOKEN) if TOKEN else 0)
print("CHANNEL:", CHANNEL_ID)
res = requests.post("https://api.telegram.org/bot" + TOKEN + "/sendMessage", data={"chat_id": CHANNEL_ID, "text": "test - البوت شغال"}, timeout=30)
print(res.status_code)
print(res.text)
