import asyncio
import os
import random
import yfinance as yf
from telegram import Bot
from datetime import datetime

TOKEN = os.getenv("BOT_TOKEN")
CHANNEL_ID = os.getenv("CHANNEL_ID")
bot = Bot(token=TOKEN)

markets = [
    {"name": "Gold", "symbol": "GC=F", "label": "XAU/USD"},
    {"name": "EUR/USD", "symbol": "EURUSD=X", "label": "EUR/USD"},
    {"name": "Smarty", "symbol": "GC=F", "label": "Smarty"},
]

def get_price(symbol):
    try:
        data = yf.Ticker(symbol).history(period="1d", interval="1m")
        return round(float(data['Close'].iloc[-1]), 4)
    except:
        return None

async def main():
    hour = datetime.now().hour
    index = (hour // 2) % len(markets)
    market = markets[index]
    price = get_price(market["symbol"])
    if not price:
        return
    direction = random.choice(["شراء 🟢 BUY", "بيع 🔴 SELL"])
    msg = f"""📊 توصية جديدة | Expert Option

💰 السوق: {market['name']} - {market['label']}
🎯 الاتجاه: {direction}
💵 نقطة الدخول: عند السعر {price}
⏱️ مدة الصفقة: 1 دقيقة
🕐 التوقيت: الآن

⚠️ إدارة رأس المال مهمة، لا تخاطر بأكثر من 2% من رصيدك.
"""
    await bot.send_message(chat_id=CHANNEL_ID, text=msg)

asyncio.run(main())
