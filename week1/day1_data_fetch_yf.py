import sys, os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from config import CSV_DIR, OUTPUT_DIR, SIGNAL_DIR
# week1/day1_data_fetch_yf.py
import yfinance as yf
import pandas as pd
import os
from config import CSV_DIR  # make sure CSV_DIR = "output/csv_yf"

# Ensure folder exists
os.makedirs(CSV_DIR, exist_ok=True)

# Define symbols and parameters
UNIVERSE = ["BTC-USD", "AAPL", "EURUSD=X"]  # Add more symbols if needed
INTERVAL = "1h"
PERIOD = "60d"

def fetch_data(symbol):
    """Fetch historical data from Yahoo Finance"""
    print(f"Fetching {symbol}...")
    try:
        df = yf.download(symbol, period=PERIOD, interval=INTERVAL)
        if df.empty:
            print(f"No data found for {symbol}")
            return None
        # Ensure consistent column names
        df = df.rename(columns={
            "Open": "Open",
            "High": "High",
            "Low": "Low",
            "Close": "Close",
            "Adj Close": "Adj_Close",
            "Volume": "Volume"
        })
        return df
    except Exception as e:
        print(f"Error fetching {symbol}: {e}")
        return None

def main():
    for sym in UNIVERSE:
        df = fetch_data(sym)
        if df is not None:
            # Save CSV in consistent naming format for day6_visualisation
            csv_file = os.path.join(CSV_DIR, f"{sym}_{INTERVAL}_ohlcv.csv")
            df.to_csv(csv_file)
            print(f"Saved CSV: {csv_file}")

if __name__ == "__main__":
    main()
