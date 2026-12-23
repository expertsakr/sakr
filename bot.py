import os
import yfinance as yf
import requests
import pandas as pd
import numpy as np

TOKEN = os.getenv("BOT_TOKEN")
CHANNEL_ID = os.getenv("CHANNEL_ID")

pairs = [
    {"ticker": "GC=F", "label": "الذهب XAUUSD"},
    {"ticker": "EURUSD=X", "label": "اليورو EURUSD"},
    {"ticker": "BTC-USD", "label": "البيتكوين BTCUSD"},
]

def rsi(close, period=14):
    delta = close.diff()
    gain = delta.where(delta > 0, 0).rolling(period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(period).mean()
    rs = gain / loss
    return 100 - (100 / (1 + rs))

def analyze(df):
    close = df["Close"].iloc[:, 0] if hasattr(df["Close"], "columns") else df["Close"]
    close = close.astype(float)

    ema20 = close.ewm(span=20).mean().iloc[-1]
    ema50 = close.ewm(span=50).mean().iloc[-1]
    r = rsi(close).iloc[-1]

    ema12 = close.ewm(span=12).mean()
    ema26 = close.ewm(span=26).mean()
    macd = ema12 - ema26
    signal_line = macd.ewm(span=9).mean()
    macd_val = macd.iloc[-1] - signal_line.iloc[-1]

    price = float(close.iloc[-1])

    votes_buy = 0
    votes_sell = 0
    reasons = []

    # 1. EMA
    if ema20 > ema50:
        votes_buy += 1
        reasons.append("EMA20 فوق EMA50 ✅ صاعد")
    else:
        votes_sell += 1
        reasons.append("EMA20 تحت EMA50 🔻 هابط")

    # 2. RSI
    if r < 30:
        votes_buy += 1
        reasons.append(f"RSI {r:.0f} تشبع بيع، ارتداد لأعلى")
    elif r > 70:
        votes_sell += 1
        reasons.append(f"RSI {r:.0f} تشبع شراء، هبوط متوقع")
    elif r > 50:
        votes_buy += 1
        reasons.append(f"RSI {r:.0f} فوق 50، زخم صاعد")
    else:
        votes_sell += 1
        reasons.append(f"RSI {r:.0f} تحت 50، زخم هابط")

    # 3. MACD
    if macd_val > 0:
        votes_buy += 1
        reasons.append("MACD إ
