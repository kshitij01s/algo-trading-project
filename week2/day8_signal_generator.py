import os
import time
import json
import pandas as pd
import redis
import mysql.connector
from datetime import datetime

# ------------------ MySQL Setup ------------------
mysql_conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="root",   # 🔑 change this if needed
    database="algo_trading_db"     # make sure DB exists
)
mysql_cursor = mysql_conn.cursor()

mysql_cursor.execute("""
CREATE TABLE IF NOT EXISTS rsi_signals (
    id INT AUTO_INCREMENT PRIMARY KEY,
    symbol VARCHAR(20),
    strategy VARCHAR(50),
    trade_signal VARCHAR(10),
    time DATETIME
)
""")

# ------------------ Redis Setup ------------------
redis_client = redis.Redis(host="localhost", port=6379, db=0)

# ------------------ Helper: Print + Pub/Sub ------------------
def save_signal(symbol, strategy, signal):
    signal_data = {
        "symbol": symbol,
        "strategy": strategy,
        "signal": signal,
        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

    # Print to console
    print("📢 New Signal:", signal_data)

    # Publish to Redis channel
    redis_client.publish("trading_signals", json.dumps(signal_data))

# ------------------ Build Signal Row (for automation) ------------------
def build_signal_row(symbol, strategy, timestamp, signal, price=0.0):
    """Return dict for automation pipeline (MySQL + Redis compatible)."""
    if isinstance(timestamp, pd.Timestamp):
        ts_str = timestamp.strftime("%Y-%m-%d %H:%M:%S")
    else:
        ts_str = str(timestamp)
    
    return {
        "symbol": symbol,
        "strategy": strategy,
        "signal": signal,
        "price": float(price),
        "time": ts_str
    }

# ------------------ Process Signal ------------------
def process_signal(row, symbol, strategy="RSI_Threshold"):
    signal_type = "BUY" if row["signal_value"] == 1 else "SELL"
    signal_time = pd.to_datetime(row["datetime"]).strftime("%Y-%m-%d %H:%M:%S")

    signal_json = {
        "symbol": symbol,
        "strategy": strategy,
        "signal": signal_type,
        "time": signal_time
    }

    # Print + publish
    save_signal(signal_json["symbol"], signal_json["strategy"], signal_json["signal"])

    # Save to MySQL
    mysql_cursor.execute(
        "INSERT INTO rsi_signals (symbol, strategy, trade_signal, time) VALUES (%s, %s, %s, %s)",
        (signal_json["symbol"], signal_json["strategy"], signal_json["signal"], signal_json["time"])
    )
    mysql_conn.commit()

    # Save to Redis (stream + latest hash)
    redis_client.xadd("signals:stream", signal_json)
    redis_client.hset(f"signal:latest:{symbol}", mapping=signal_json)

# ------------------ Main Loop ------------------
def main():
    signals_folder = "output/signals/"
    processed_files = set()

    print("🔄 Watching for new RSI signals... (Press CTRL+C to stop)")
    while True:
        for file in os.listdir(signals_folder):
            if file.endswith("_rsi_signals.csv") and file not in processed_files:
                filepath = os.path.join(signals_folder, file)
                print(f"\n📂 Processing: {filepath}")
                df = pd.read_csv(filepath)

                symbol = file.split("_")[0]  # e.g. BTC-USD_1h_rsi_signals.csv -> BTC-USD

                if "signal_value" in df.columns:
                    trade_signals = df[df["signal_value"] != 0]
                    for _, row in trade_signals.iterrows():
                        process_signal(row, symbol)

                processed_files.add(file)

        time.sleep(5)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n🛑 Stopped by user.")
        mysql_cursor.close()
        mysql_conn.close()
