import os
import yfinance as yf
import requests
import pandas as pd

TOKEN = os.getenv("BOT_TOKEN")
CHANNEL_ID = os.getenv("CHANNEL_ID")

pairs = [
    {"ticker": "GC=F", "label": "GOLD XAUUSD"},
    {"ticker": "EURUSD=X", "label": "EURUSD"},
    {"ticker": "BTC-USD", "label": "BTCUSD"},
]

def rsi_calc(close, period=14):
    delta = close.diff()
    gain = delta.where(delta > 0, 0).rolling(period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(period).mean()
    rs = gain / loss
    return 100 - (100 / (1 + rs))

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
        ema20 = float(close.ewm(span=20).mean().iloc[-1])
        ema50 = float(close.ewm(span=50).mean().iloc[-1])
        r = float(rsi_calc(close).iloc[-1])
        ema12 = close.ewm(span=12).mean()
        ema26 = close.ewm(span=26).mean()
        macd = ema12 - ema26
        sig = macd.ewm(span=9).mean()
        macd_val = float(macd.iloc[-1] - sig.iloc[-1])
        vb = 0
        vs = 0
        reasons = []
        if ema20 > ema50:
            vb += 1
            reasons.append("EMA20 above EMA50 - uptrend")
        else:
            vs += 1
            reasons.append("EMA20 below EMA50 - downtrend")
        if r < 30:
            vb += 1
            reasons.append("RSI oversold - bounce up")
        elif r > 70:
            vs += 1
            reasons.append("RSI overbought - drop expected")
        elif r > 50:
            vb += 1
            reasons.append("RSI above 50 - bullish momentum")
        else:
            vs += 1
            reasons.append("RSI below 50 - bearish momentum")
        if macd_val > 0:
            vb += 1
            reasons.append("MACD positive")
        else:
            vs += 1
            reasons.append("MACD negative")
        if vb > vs:
            signal = "BUY"
            tp = price * 1.003
            sl = price * 0.997
        elif vs > vb:
            signal = "SELL"
            tp = price * 0.997
            sl = price * 1.003
        else:
            continue
        txt = "\n".join(reasons)
        msg = "Expert Option Signal\nPair: " + pair["label"] + "\nSignal: " + signal + "\nStrength: " + str(max(vb, vs)) + "/3\nPrice: " + str(round(price, 2)) + "\nTarget: " + str(round(tp, 2)) + "\nStop: " + str(round(sl, 2)) + "\nRSI: " + str(round(r, 1)) + "\nAnalysis:\n" + txt
        res = requests.post("https://api.telegram.org/bot" + TOKEN + "/sendMessage", data={"chat_id": CHANNEL_ID, "text": msg}, timeout=30)
        print(pair["label"], res.status_code)
    except Exception as e:
        print("Error " + pair["label"] + ": " + str(e))
print("Done")
