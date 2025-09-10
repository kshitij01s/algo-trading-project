# week2/day10_automation.py
"""
Automation: every N seconds fetch latest data for each symbol, compute indicators, generate EMA + RSI signals.
Usage: python week2/day10_automation.py
"""

import sys
import os
import time
import schedule
import pandas as pd
import yfinance as yf
from datetime import datetime

# local imports
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from config import CSV_DIR, OUTPUT_DIR, SIGNAL_DIR, UNIVERSE, POLL_INTERVAL_SECONDS
from week1.day5_ema_strategy import generate_ema_signals
from week2.day8_signal_generator import build_signal_row

# Redis & MySQL integration
import redis
import mysql.connector
import warnings
warnings.simplefilter(action="ignore", category=FutureWarning)

# ------------------ Ensure directories ------------------
os.makedirs(CSV_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(SIGNAL_DIR, exist_ok=True)

# ------------------ MySQL Setup ------------------
mysql_conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="root",
    database="algo_trading_db"
)
mysql_cursor = mysql_conn.cursor()
mysql_cursor.execute("""
CREATE TABLE IF NOT EXISTS signals (
    id INT AUTO_INCREMENT PRIMARY KEY,
    symbol VARCHAR(20),
    strategy VARCHAR(50),
    trade_signal VARCHAR(10),
    price FLOAT,
    time DATETIME
)
""")

# ------------------ Redis Setup ------------------
redis_client = redis.Redis(host='localhost', port=6379, db=0)

# ------------------ Fetch latest data ------------------
def fetch_latest_and_save(symbol, interval="1m", n_bars=120):
    """Fetch OHLCV data using yfinance and save as CSV."""
    try:
        ticker = yf.Ticker(symbol)
        df = ticker.history(period="1d", interval=interval)
        df = df.tail(n_bars).reset_index()

        # Normalize column names
        df.rename(columns={
            "Datetime": "datetime",
            "Date": "datetime",
            "Open": "open",
            "High": "high",
            "Low": "low",
            "Close": "close",
            "Volume": "volume"
        }, inplace=True)

        path = os.path.join(CSV_DIR, f"{symbol}_{interval}.csv")
        df.to_csv(path, index=False)
        return path
    except Exception as e:
        print(f"Fetch error {symbol}: {e}")
        return None

# ------------------ Save signal to MySQL + Redis ------------------
def save_signal(sig):
    # MySQL
    mysql_cursor.execute(
        "INSERT INTO signals (symbol, strategy, trade_signal, price, time) VALUES (%s, %s, %s, %s, %s)",
        (sig["symbol"], sig["strategy"], sig["signal"], sig["price"], sig["time"])
    )
    mysql_conn.commit()

    # Redis
    redis_client.xadd("signals:stream", sig)
    redis_client.hset(f"signal:latest:{sig['symbol']}", mapping=sig)

# ------------------ Job ------------------
def job():
    print(f"\n{datetime.now()} - Automation job start")
    for sym, exch in UNIVERSE:
        csv_path = fetch_latest_and_save(sym, interval="1m", n_bars=200)
        if not csv_path:
            continue

        try:
            df = pd.read_csv(csv_path, parse_dates=["datetime"]).set_index("datetime")

            # ------------------ Compute EMA ------------------
            df["EMA20"] = df["close"].ewm(span=20, adjust=False).mean()
            df["EMA50"] = df["close"].ewm(span=50, adjust=False).mean()

            # ------------------ Compute RSI (robust) ------------------
            if "close" in df.columns and len(df) > 1:
                delta = df["close"].diff()
                gain = delta.clip(lower=0)
                loss = -1 * delta.clip(upper=0)

                avg_gain = gain.rolling(window=14, min_periods=1).mean()
                avg_loss = loss.rolling(window=14, min_periods=1).mean()

                rs = avg_gain / avg_loss.replace(0, 1e-10)  # avoid div by zero
                df["RSI14"] = 100 - (100 / (1 + rs))

                # 👀 Debug: show latest RSI
                print(f"{sym} latest RSI14 = {df['RSI14'].iloc[-1]:.2f}")
            else:
                df["RSI14"] = None

            df.reset_index(inplace=True)
        except Exception as e:
            print(f"Indicator compute error {sym}: {e}")
            continue

        # ------------------ Generate EMA signals ------------------
        try:
            signals_df = generate_ema_signals(df)
            if not signals_df.empty:
                for idx, row in signals_df.iterrows():
                    sig = build_signal_row(sym, "EMA_Crossover", row["datetime"], row["signal"], row["close"])
                    print("Generated EMA signal:", sig)
                    save_signal(sig)
        except Exception as e:
            print(f"EMA signal error {sym}: {e}")

        # ------------------ Generate RSI signals ------------------
        try:
            if "RSI14" not in df.columns:
                print(f"RSI signal error {sym}: RSI14 column missing")
            else:
                last_row = df.dropna(subset=["RSI14"]).iloc[-1] if not df["RSI14"].dropna().empty else None
                if last_row is None:
                    print(f"RSI signal error {sym}: RSI14 not available or NaN")
                else:
                    rsi_value = last_row["RSI14"]
                    print(f"{sym} latest RSI14 = {rsi_value:.2f}")

                    signal = None
                    if rsi_value < 30:
                        signal = "BUY"
                    elif rsi_value > 70:
                        signal = "SELL"

                        if signal:
                            sig = build_signal_row(
                            sym, "RSI_Threshold",
                            last_row["datetime"], signal, last_row["close"]
                )
                            print("Generated RSI signal:", sig)
                            save_signal(sig)
                        else:
                            print(f"{sym} latest RSI14 = {rsi_value:.2f} (no trade signal)")
        except Exception as e:
            print(f"RSI signal error {sym}: {e}")



    print(f"{datetime.now()} - Automation job done")



# ------------------ Main ------------------
if __name__ == "__main__":
    job()  # run immediately
    schedule.every(POLL_INTERVAL_SECONDS).seconds.do(job)
    print(f"Scheduler started — polling every {POLL_INTERVAL_SECONDS} seconds")
    while True:
        schedule.run_pending()
        time.sleep(1)
