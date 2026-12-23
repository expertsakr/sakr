import os
import yfinance as yf
import requests

TOKEN = os.getenv("BOT_TOKEN")
CHANNEL_ID = os.getenv("CHANNEL_ID")

pairs = [
    {"ticker": "GC=F", "label": "GOLD"},
    {"ticker": "EURUSD=X", "label": "EURUSD"},
    {"ticker": "GBPUSD=X", "label": "GBPUSD"},
]

for pair in pairs:
    try:
        df = yf.download(pair["ticker"], period="1d", interval="1m", progress=False, auto_adjust=True)
        if df is None or df.empty:
            print("Skipped " + pair["label"])
            continue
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
        print(pair["label"], res.status_code)
    except Exception as e:
        print("Error " + pair["label"] + ": " + str(e))
print("Done")
