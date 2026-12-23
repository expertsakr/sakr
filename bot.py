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

def rsi_calc(close, period=14):
    delta = close.diff()
    gain = delta.where(delta > 0, 0).rolling(period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(period).mean()
    rs = gain / loss
    return 100 - (100 / (1 + rs))

try:
    df = yf.download(pair["ticker"], period="1d", interval="1m", progress=False, auto_adjust=True)
    close = df["Close"]
    if hasattr(close, "columns"):
        close = close.iloc[:, 0]
    close = close.astype(float)
    r = float(rsi_calc(close).iloc[-1])

    if r < 30:
        signal = "شراء"
    elif r > 70:
        signal = "بيع"
    elif r > 50:
        signal = "شراء"
    else:
        signal = "بيع"

    msg = "توصية : ExpertOption\nالسوق : " + pair["label"]
