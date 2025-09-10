# week1/day3_indicators.py
"""
Compute technical indicators (EMA, SMA, RSI) for CSV OHLCV data
and save results for visualization.
Usage: python week1/day3_indicators.py
"""

import sys, os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from config import CSV_DIR, OUTPUT_DIR

import pandas as pd
import pandas_ta as ta
import matplotlib.pyplot as plt

# Ensure output folder exists
os.makedirs(CSV_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Parameters
EMA_SHORT = 20
EMA_LONG = 50
SMA_SHORT = 20
SMA_LONG = 50
RSI_PERIOD = 14
INTERVAL = "1h"

def compute_indicators(df):
    """Compute EMA20, EMA50, SMA20, SMA50, RSI"""
    # detect Close column
    close_col = "close" if "close" in df.columns else "Close" if "Close" in df.columns else None
    if close_col is None:
        raise ValueError("No Close column found in dataframe")

    df["EMA20"] = ta.ema(df[close_col], length=EMA_SHORT)
    df["EMA50"] = ta.ema(df[close_col], length=EMA_LONG)
    df["SMA20"] = df[close_col].rolling(SMA_SHORT).mean()
    df["SMA50"] = df[close_col].rolling(SMA_LONG).mean()
    df["RSI"] = ta.rsi(df[close_col], length=RSI_PERIOD)
    return df

def process_file(csv_path, plot=False):
    """Load CSV, compute indicators, save to OUTPUT_DIR"""
    try:
        df = pd.read_csv(
            csv_path,
            parse_dates=[0],
            date_format="%Y-%m-%d %H:%M:%S"
        )
    except Exception as e:
        print(f"Skipping {csv_path}: error reading CSV ({e})")
        return None

    # Standardize column names
    df.columns = [c.lower() for c in df.columns]
    df = df.set_index(df.columns[0]).sort_index()
    df = df.apply(pd.to_numeric, errors='coerce')
    df.dropna(inplace=True)

    # Skip if no close column
    if "close" not in df.columns:
        print(f"Skipping {csv_path} - no Close column")
        return None

    # Compute indicators
    df = compute_indicators(df)

    # Save
    symbol = os.path.basename(csv_path).replace(".csv", "")
    out_path = os.path.join(OUTPUT_DIR, f"{symbol}_{INTERVAL}_indicators.csv")
    df.to_csv(out_path)
    print(f"Indicators saved: {out_path}")

    # Optional plot
    if plot:
        plt.figure(figsize=(12,6))
        plt.plot(df.index, df["close"], label="Close", color="black")
        plt.plot(df.index, df["EMA20"], label="EMA20", color="blue")
        plt.plot(df.index, df["EMA50"], label="EMA50", color="red")
        plt.title(f"{symbol} Close + EMA20/EMA50")
        plt.legend()
        plt.show()

        plt.figure(figsize=(12,3))
        plt.plot(df.index, df["RSI"], label="RSI", color="purple")
        plt.axhline(70, color="red", linestyle="--")
        plt.axhline(30, color="green", linestyle="--")
        plt.title(f"{symbol} RSI")
        plt.legend()
        plt.show()

    return df

def main():
    files = [f for f in os.listdir(CSV_DIR) if f.endswith(".csv")]
    files = [os.path.join(CSV_DIR, f) for f in files]
    if not files:
        print("No CSV files found in", CSV_DIR)
        return
    for f in files:
        try:
            process_file(f, plot=True)  # enable plotting for comparison
        except Exception as e:
            print("Error processing", f, e)

if __name__ == "__main__":
    main()
