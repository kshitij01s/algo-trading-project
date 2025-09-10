# config.py
import os

# Timeframe for Yahoo Finance download
PERIOD = "60d"        # last 60 days
INTERVAL = "1h"       # 1-hour candles
# ==========================
# Base directories
# ==========================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_DIR = os.path.join(BASE_DIR, "output", "csv")        # CSVs for raw/fetched data
OUTPUT_DIR = os.path.join(BASE_DIR, "output", "indicators")  # CSVs with indicators
SIGNAL_DIR = os.path.join(BASE_DIR, "output", "signals")     # Generated signals
PLOTS_DIR = os.path.join(BASE_DIR, "output", "plots")        # Plots for visualization

# Ensure directories exist
os.makedirs(CSV_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(SIGNAL_DIR, exist_ok=True)
os.makedirs(PLOTS_DIR, exist_ok=True)

# ==========================
# Universe of symbols
# ==========================
# Format: list of tuples (symbol, source/platform)
UNIVERSE = [
    ("BTC-USD", "YF"),     # Yahoo Finance
    ("ETH-USD", "YF"),     
    ("AAPL", "NASDAQ"),    
    ("EURUSD=X", "FX_IDC") 
]

# ==========================
# Database Config
# ==========================
MYSQL_URI = "mysql+pymysql://root:root@localhost:3306/algotrading"
REDIS_URL = "redis://localhost:6379/0"  # Redis for signals


# config.py
MYSQL_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "your_password",
    "database": "trading_db"
}

REDIS_CONFIG = {
    "host": "localhost",
    "port": 6379,
    "db": 0
}

# ==========================
# TradingView credentials (if needed)
# ==========================
TV_USER = None
TV_PASSWORD = None

# ==========================
# Scheduler config
# ==========================
POLL_INTERVAL_SECONDS = 60  # Fetch/update every 60s

# ==========================
# File/DB table naming
# ==========================
DB_TABLE_PREFIX = "ohlcv"  # Table name format: ohlcv_<symbol>_<source>
