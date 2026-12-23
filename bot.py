import os
from datetime import datetime, timezone
import yfinance as yf
import requests

TOKEN = os.getenv("BOT_TOKEN")
CHANNEL_ID = os.getenv("CHANNEL_ID")

pairs = [
    {"ticker": "GC=F", "label": "Gold"},
    {"ticker": "EURUSD=X", "label": "EUR/USD"},
    {"ticker": "BTC-USD", "label": "BTC/USD"},
]

hour = datetime.now(timezone.utc).hour
index = hour % 3
pair = pairs[index]
print("Hour:", hour, "Pair:", pair["label"])

def rsi_calc(close, period=14):
    delta = close.diff()
    gain = delta.where(delta > 0, 0).rolling(period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(period).mean()
    rs = gain / loss
    return 100 - (100 / (1 + rs))

try:
    df = yf.download(pair["ticker"], period="5d", interval="1h", progress=False, auto_adjust=True)
    close = df["Close"]
    if hasattr(close, "columns"):
        close = close.iloc[:, 0]
    close = close.astype(float)
    price = float(close.iloc[-1])
    r = float(rsi_calc(close).iloc[-1])

    if r < 30:
        signal = "CALL - صعود"
        reason = "RSI تشبع بيع - ارتداد لاعلى"
    elif r > 70:
        signal = "PUT - هبوط"
        reason = "RSI تشبع شراء - هبوط متوقع"
    elif r > 50:
        signal = "CALL - صعود"
        reason = "RSI فوق 50 - زخم صاعد"
    else:
        signal = "PUT - هبوط"
        reason = "RSI تحت 50 - زخم هابط"

    msg = "توصية Expert Option - خيارات ثنائية\nالسوق: " + pair["label"] + "\nالاشارة: " + signal + "\nالمؤشر: RSI\nقيمة RSI: " + str(round(r, 1)) + "\nالسعر الحالي: " + str(round(price, 2)) + "\nمدة الصفقة: شمعة 1 ساعة\nوقت الدخول: فورا\nالتحليل: " + reason + "\nادارة راس مال 2% فقط"
    res = requests.post("https://api.telegram.org/bot" + TOKEN + "/sendMessage", data={"chat_id": CHANNEL_ID, "text": msg}, timeout=30)
    print(res.status_code)
except Exception as e:
    print("Error: " + str(e))
print("Done")
