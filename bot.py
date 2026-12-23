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
        macd_val = float(macd.iloc
