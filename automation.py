# week2/day10_automation.py
"""
Full automation pipeline:
- Fetch data
- Compute indicators
- Generate EMA & RSI signals
- Visualize results
- Schedule to run automatically every minute
"""

import os
import pandas as pd
import yfinance as yf
from datetime import datetime
import schedule
import time

from config import CSV_DIR, OUTPUT_DIR, SIGNAL_DIR

# ------------------ SYMBOLS & INTERVAL ------------------
INTERVAL = "1h"
SYMBOLS = ["BTC-USD", "AAPL", "EURUSD=X"]

# ------------------ Ensure directories ------------------
os.makedirs(CSV_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(SIGNAL_DIR, exist_ok=True)

# ------------------ Fetch Data ------------------
def fetch_data(symbol):
    """Fetch latest OHLCV data from Yahoo Finance"""
    try:
        df = yf.download(symbol, period="60d", interval=INTERVAL)
        df.index.name = "datetime"
        path = os.path.join(CSV_DIR, f"{symbol}_{INTERVAL}.csv")
        df.to_csv(path)
        print(f"{datetime.now()} - Saved CSV for {symbol}")
        return df
    except Exception as e:
        print(f"Failed to fetch {symbol}: {e}")
        return None

# ------------------ EMA Signals ------------------
def generate_ema_signals(df):
    """Generate EMA crossover signals"""
    df = df.copy()
    df["EMA5"] = df["Close"].ewm(span=5, adjust=False).mean()
    df["EMA20"] = df["Close"].ewm(span=20, adjust=False).mean()
    df["signal"] = 0
    df.loc[df["EMA5"] > df["EMA20"], "signal"] = 1  # BUY
    df.loc[df["EMA5"] < df["EMA20"], "signal"] = -1  # SELL
    signals = df[df["signal"] != 0][["signal"]]
    return df, signals

# ------------------ RSI Signals ------------------
def generate_rsi_signals(df, period=14):
    """Generate RSI signals"""
    df = df.copy()
    delta = df["Close"].diff()
    gain = delta.clip(lower=0)
    loss = -1 * delta.clip(upper=0)
    avg_gain = gain.rolling(period).mean()
    avg_loss = loss.rolling(period).mean()
    rs = avg_gain / avg_loss
    df["RSI"] = 100 - (100 / (1 + rs))
    df["signal_value"] = 0
    df.loc[df["RSI"] < 30, "signal_value"] = 1  # BUY
    df.loc[df["RSI"] > 70, "signal_value"] = -1  # SELL
    signals = df[df["signal_value"] != 0][["signal_value"]]
    return df, signals

# ------------------ Process Symbol ------------------
def process_symbol(symbol):
    """Fetch, compute indicators, generate signals"""
    df = fetch_data(symbol)
    if df is None or df.empty:
        return

    # EMA signals
    df, ema_signals = generate_ema_signals(df)
    if not ema_signals.empty:
        ema_path = os.path.join(SIGNAL_DIR, f"{symbol}_{INTERVAL}_ema_signals.csv")
        ema_signals.to_csv(ema_path)
        print(f"{datetime.now()} - EMA signals saved: {ema_path}")

    # RSI signals
    df, rsi_signals = generate_rsi_signals(df)
    if not rsi_signals.empty:
        rsi_path = os.path.join(SIGNAL_DIR, f"{symbol}_{INTERVAL}_rsi_signals.csv")
        rsi_signals.to_csv(rsi_path)
        print(f"{datetime.now()} - RSI signals saved: {rsi_path}")

# ------------------ Scheduled Job ------------------
def job():
    print(f"\n{datetime.now()} - Running automation job...")
    for symbol in SYMBOLS:
        process_symbol(symbol)
    print(f"{datetime.now()} - Job completed.\n")

# ------------------ Main ------------------
def main():
    # Schedule job every 1 minute
    schedule.every(1).minutes.do(job)

    # Run once immediately
    job()

    while True:
        schedule.run_pending()
        time.sleep(5)

if __name__ == "__main__":
    main()
