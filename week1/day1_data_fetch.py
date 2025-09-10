import sys, os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from config import CSV_DIR, OUTPUT_DIR, SIGNAL_DIR
# week1/day1_data_fetch.py
"""
Fetch historical OHLCV from Yahoo Finance and save CSVs for TradingView/Yahoo pipelines.
Usage: python week1/day1_data_fetch.py
"""

import yfinance as yf
import pandas as pd
import os
from config import UNIVERSE, CSV_DIR, OUTPUT_DIR

# Ensure output directories exist
os.makedirs(CSV_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

INTERVAL = "1h"
PERIOD = "60d"

def fetch_symbol(symbol):
    """
    Fetch OHLCV data using yfinance
    :param symbol: e.g. 'BTC-USD'
    :return: pandas DataFrame with datetime index
    """
    try:
        print(f"Fetching {symbol}...")
        df = yf.download(tickers=symbol, interval=INTERVAL, period=PERIOD)
        if df.empty:
            print(f"No data found for {symbol}")
            return None
        df.index.name = "datetime"
        # Standardize column names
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
    """
    Fetch data for all symbols in UNIVERSE and save to CSV_DIR
    """
    for sym, exch in UNIVERSE:
        df = fetch_symbol(sym)
        if df is not None:
            # Save CSV with consistent naming for day6_visualisation
            fname = f"{sym.replace('/', '_')}_1h_indicators.csv"
            path = os.path.join(CSV_DIR, fname)
            df.to_csv(path)
            print(f"Saved CSV: {path}")

if __name__ == "__main__":
    main()
