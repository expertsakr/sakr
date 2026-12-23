import os
import yfinance as yf
import requests
from datetime import datetime, timezone

TOKEN = os.getenv("BOT_TOKEN")
CHANNEL_ID = os.getenv("CHANNEL_ID")

pairs = [
    {"ticker": "GC=F", "label": "GOLD"},
    {"ticker": "EURUSD=X", "label": "EURUSD"},
    {"ticker": "GBPUSD=X", "label": "GBPUSD"},
]

hour = datetime.now(timezone.utc).hour
pair = pairs[hour % 3]
print("Hour:", hour, "Pair:", pair["label"])

try:
    df = yf.download(pair["ticker"], period="1d", interval="1m", progress=False, auto_adjust=True)
    if df is None or df.empty:
        print("1m empty, trying 1h")
        df = yf.download(pair["ticker"], period="5d", interval="1h", progress=False, auto_adjust=True)
    close = df["Close"]
    if hasattr(close, "columns"):
        close = close.iloc[:, 0]
    close = close.astype(float)
    delta = close.diff()
    gain = delta.where(delta > 0, 0).rolling(14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(14).mean()
    rs = gain / loss
    rsi = 100 - (100 / (1 + rs))
    r = float(rsi.iloc[-1])
    if r < 30:
        signal = "BUY - CALL"
    elif r > 70:
        signal = "SELL - PUT"
    elif r > 50:
        signal = "BUY - CALL"
    else:
        signal = "SELL - PUT"
    msg = "Expert Option Signal\nPair: " + pair["label"] + "\nSignal: " + signal + "\nRSI: " + str(round(r, 1)) + "\nDuration: 2 Minutes"
    res = requests.post("https://api.telegram.org/bot" + TOKEN + "/sendMessage", data={"chat_id": CHANNEL_ID, "text": msg}, timeout=30)
    print("Telegram:", res.status_code)
except Exception as e:
    print("Error: " + str(e))
print("Done")
