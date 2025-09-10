# week2/final_demo.py
"""
Final demo: fetch live data, compute indicators, generate EMA & RSI signals,
publish to Redis/DB, and visualize all charts.
Usage: python week2/final_demo.py
"""

import pandas as pd
import yfinance as yf
import os
from datetime import datetime
import sys

# Add parent folder to path
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from config import UNIVERSE, CSV_DIR, OUTPUT_DIR
from week1.day5_ema_strategy import generate_signals as ema_generate_signals
from week2.day8_signal_generator import build_signal_row
from week1.day6_visualisation import visualize_all_sources

# Ensure folders exist
os.makedirs(CSV_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

def fetch_and_save(symbol, interval="1m", lookback="1d"):
    """Fetch recent OHLCV from Yahoo Finance and save CSV."""
    try:
        df = yf.download(symbol, period=lookback, interval=interval, progress=False)
        df = df.reset_index()
        df.columns = [c.lower() for c in df.columns]
        path = os.path.join(CSV_DIR, f"{symbol}_{interval}.csv")
        df.to_csv(path, index=False)
        return path
    except Exception as e:
        print("❌ Fetch error:", symbol, e)
        return None

def compute_indicators(df):
    """Compute EMA20, EMA50, RSI14"""
    df = df.copy()
    df["EMA20"] = df["close"].ewm(span=20, adjust=False).mean()
    df["EMA50"] = df["close"].ewm(span=50, adjust=False).mean()
    df["RSI14"] = df["close"].diff().rolling(14).apply(lambda x: x.mean() / (x.std() + 1e-9), raw=False)
    return df

def generate_signals(df, symbol):
    """Generate EMA and RSI signals and merge them"""
    signals_list = []

    # EMA signals
    df_ema, sig_ema = ema_generate_signals(df)
    if not sig_ema.empty:
        sig_ema["strategy"] = "EMA_Crossover"
        signals_list.append(sig_ema)

    # RSI signals
    df_rsi = df.copy()
    df_rsi["position"] = 0
    df_rsi.loc[df_rsi["RSI14"] < 30, "position"] = 1
    df_rsi.loc[df_rsi["RSI14"] > 70, "position"] = 0
    df_rsi["pos_change"] = df_rsi["position"].diff().fillna(0)
    rsi_signals = []
    for ts, row in df_rsi.iterrows():
        if row["pos_change"] == 1:
            rsi_signals.append({"datetime": ts, "signal": "BUY", "price": row["close"], "strategy":"RSI"})
        elif row["pos_change"] == -1:
            rsi_signals.append({"datetime": ts, "signal": "SELL", "price": row["close"], "strategy":"RSI"})
    if rsi_signals:
        sig_rsi = pd.DataFrame(rsi_signals).set_index("datetime")
        signals_list.append(sig_rsi)

    # Merge signals
    if signals_list:
        combined_signals = pd.concat(signals_list).sort_index()
        return combined_signals
    else:
        return pd.DataFrame()

def publish_signals(symbol, signals_df):
    """Publish merged signals to Redis/DB"""
    if signals_df.empty:
        return
    for _, row in signals_df.iterrows():
        sig = build_signal_row(symbol, row["strategy"], row.name, row["signal"], row["price"])
        try:
            from utils.redis_client import publish_signal as pub
            from utils.db import append_signals
            pub("signals", sig)
            append_signals(pd.DataFrame([sig]), table_name="signals")
            print("📢 Published:", sig)
        except Exception as e:
            print("❌ Publish/DB error:", e)

def main():
    print(f"\n=== Final Demo Run @ {datetime.now()} ===")

    # Step 1: Fetch live data & save CSV
    for sym, exch in UNIVERSE:
        csv_path = fetch_and_save(sym, interval="1m", lookback="2d")
        if not csv_path:
            continue

        # Step 2: Compute indicators
        df = pd.read_csv(csv_path, parse_dates=["datetime"]).set_index("datetime")
        df = compute_indicators(df)
        ind_path = csv_path.replace(".csv", "_indicators.csv")
        df.reset_index().to_csv(ind_path, index=False)
        print(f"✅ Indicators saved: {ind_path}")

        # Step 3: Generate merged EMA + RSI signals
        combined_signals = generate_signals(df, sym)

        # Step 4: Publish signals
        publish_signals(sym, combined_signals)

    # Step 5: Visualize all sources including combined signals
    print("\n=== Visualizing all sources ===")
    visualize_all_sources()
    print("=== Final Demo Complete ===")

if __name__ == "__main__":
    main()
