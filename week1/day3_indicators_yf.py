import sys, os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from config import CSV_DIR, OUTPUT_DIR, SIGNAL_DIR
# week1/day3_indicators_yf.py
"""
Compute technical indicators (EMA, SMA, RSI) for Yahoo Finance CSVs
and save in OUTPUT_DIR ready for visualization.
"""
# Input (raw ohlcv) CSVs directory
CSV_DIR = os.path.join("output", "csv")

# Output (indicators) directory
IND_DIR = os.path.join("output", "indicators")

# Make sure output directory exists
os.makedirs(IND_DIR, exist_ok=True)

import yfinance as yf
import pandas as pd
import os
from config import PERIOD, INTERVAL, CSV_DIR, OUTPUT_DIR
symbol = "AAPL"  # example, loop over UNIVERSE later
csv_path = os.path.join(CSV_DIR, f"{symbol}_1h.csv") 
# Ensure output directories exist
os.makedirs(CSV_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

# EMA, SMA, RSI parameters
EMA_SHORT = 20
EMA_LONG = 50
SMA_SHORT = 20
SMA_LONG = 50
RSI_PERIOD = 14
INTERVAL = "1h"

def compute_indicators(df):
    """Compute basic indicators like SMA, EMA, RSI"""
    close = df["close"]  # lowercase

    # SMA & EMA
    df["sma_20"] = close.rolling(window=20).mean()
    df["ema_20"] = close.ewm(span=20, adjust=False).mean()

    # RSI
    delta = close.diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
    rs = gain / loss
    df["rsi_14"] = 100 - (100 / (1 + rs))

    return df


def process_csv(file_path: str):
    print(f"Processing {file_path}...")

    # Explicitly set the column names since the CSV has no proper header
    col_names = ["datetime", "close", "high", "low", "open", "volume"]

    # Skip the first 0,1 lines (Ticker/Meta) if present, force our headers
    df = pd.read_csv(file_path, skiprows=[0, 1], names=col_names, header=0)

    # Normalize columns just in case
    df.columns = [c.strip().lower() for c in df.columns]

    print(f"Loaded {len(df)} rows, columns: {df.columns.tolist()}")
    print(df.head())

    # Convert datetime column
    if "datetime" in df.columns:
        df["datetime"] = pd.to_datetime(df["datetime"], errors="coerce")
        df = df.set_index("datetime")
    else:
        raise ValueError("No datetime column found!")

    # Check for close column
    if "close" not in df.columns:
        raise ValueError(f"No 'close' column found. Columns are: {df.columns}")

    # Compute indicators
    df = compute_indicators(df)

    # Save output
    out_file = os.path.join(IND_DIR, os.path.basename(file_path).replace("ohlcv", "indicators"))
    df.to_csv(out_file)
    print(f"✅ Saved indicators to {out_file}")




def main():
    files = [f for f in os.listdir(CSV_DIR) if f.endswith("_ohlcv.csv")]
    if not files:
        print("No CSV files found in", CSV_DIR)
        return
    for file in files:
        process_csv(os.path.join(CSV_DIR, file))

if __name__ == "__main__":
    main()

