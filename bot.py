import os
import yfinance as yf
import requests

TOKEN = os.getenv("BOT_TOKEN")
CHANNEL_ID = os.getenv("CHANNEL_ID")

pairs = [
    {"ticker": "GC=F", "label": "GOLD"},
    {"ticker": "EURUSD=X", "label": "EURUSD"},
    {"ticker": "BTC-USD", "label": "BTCUSD"},
]

for pair in pairs:
    try:
        df = yf.download(pair["ticker"], period="5d", interval="1h", progress=False, auto_adjust=True)
        if df is None or df.empty:
            print("Skipped " + pair["label"])
            continue
        close = df["Close"]
        if hasattr(close, "columns"):
            close = close.iloc[:, 0]
        close = close.astype(float)
        price = float(close.iloc[-1])
        delta = close.diff()
        gain = delta.where(delta > 0, 0).rolling(14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(14).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        r = float(rsi.iloc[-1])
        if r < 30:
            signal = "BUY"
            reason = "RSI oversold"
        elif r > 70:
            signal = "SELL"
            reason = "RSI overbought"
        elif r > 50:
            signal = "BUY"
            reason = "RSI above 50"
        else:
            signal = "SELL"
            reason = "RSI below 50"
        msg = "Expert Option Signal\nPair: " + pair["label"] + "\nSignal: " + signal + "\nRSI: " + str(round(r, 1)) + "\nPrice: " + str(round(price, 2)) + "\nAnalysis: " + reason
        res = requests.post("https://api.telegram.org/bot" + TOKEN + "/sendMessage", data={"chat_id": CHANNEL_ID, "text": msg}, timeout=30)
        print(pair["label"], res.status_code)
    except Exception as e:
        print("Error " + pair["label"] + ": " + str(e))
print("Done")
