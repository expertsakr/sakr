import os
from datetime import datetime, timezone
import yfinance as yf
import requests

TOKEN = os.getenv("BOT_TOKEN")
CHANNEL_ID = os.getenv("CHANNEL_ID")

pairs = [
    {"ticker": "GC=F", "label": "الذهب XAUUSD"},
    {"ticker": "EURUSD=X", "label": "اليورو / دولار EURUSD"},
    {"ticker": "BTC-USD", "label": "البيتكوين BTCUSD"},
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
        signal = "شراء BUY"
        reason = "RSI تشبع بيع - ارتداد لاعلى"
        tp = price * 1.003
        sl = price * 0.997
    elif r > 70:
        signal = "بيع SELL"
        reason = "RSI تشبع شراء - هبوط متوقع"
        tp = price * 0.997
        sl = price * 1.003
    elif r > 50:
        signal = "شراء BUY"
        reason = "RSI فوق 50 - زخم صاعد"
        tp = price * 1.002
        sl = price * 0.998
    else:
        signal = "بيع SELL"
        reason = "RSI تحت 50 - زخم هابط"
        tp = price * 0.998
        sl = price * 1.002

    msg = "توصية Expert Option\nالزوج: " + pair["label"] + "\nالاشارة: " + signal + "\nالمؤشر: RSI\nقيمة RSI: " + str(round(r, 1)) + "\nالسعر: " + str(round(price, 2)) + "\nالهدف: " + str(round(tp, 2)) + "\nوقف الخسارة: " + str(round(sl, 2)) + "\nالتحليل: " + reason + "\nفريم: 1 ساعة - ادارة راس مال 2% فقط"
    res = requests.post("https://api.telegram.org/bot" + TOKEN + "/sendMessage", data={"chat_id": CHANNEL_ID, "text": msg}, timeout=30)
    print(res.status_code)
except Exception as e:
    print("Error: " + str(e))
print("Done")
