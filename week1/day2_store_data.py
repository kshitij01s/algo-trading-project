# week1/day2_store_data.py
"""
Load CSV files produced by day1, save to MySQL tables via SQLAlchemy.
Usage: python week1/day2_store_data.py
"""

import sys
import os
import glob
import pandas as pd
from sqlalchemy import create_engine

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from config import CSV_DIR, DB_TABLE_PREFIX
from utils.db import save_ohlcv_df

# MySQL credentials
MYSQL_USER = "root"
MYSQL_PASSWORD = "root"  
MYSQL_HOST = "localhost"
MYSQL_DB = "algo_trading_db"

# Connect to MySQL
engine = create_engine(f"mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}@{MYSQL_HOST}/{MYSQL_DB}")

def csv_to_mysql():
    """
    Read all CSVs in CSV_DIR and store them into MySQL tables.
    """
    files = glob.glob(os.path.join(CSV_DIR, "*.csv"))
    if not files:
        print("No CSV files found in", CSV_DIR)
        return

    for f in files:
        try:
            # Try parsing datetime column if exists
            df = pd.read_csv(f, parse_dates=["datetime"])
        except Exception:
            df = pd.read_csv(f)

        # Create a table name
        base = os.path.basename(f).replace(".csv", "")
        table = f"{DB_TABLE_PREFIX}_{base.lower()}"
        print(f"Saving {f} -> table {table}")

        # Save to MySQL
        try:
            df.to_sql(table, engine, if_exists="replace", index=False)
        except Exception as e:
            print("Error saving table:", table, e)

    print("All CSVs saved to MySQL.")


if __name__ == "__main__":
    csv_to_mysql()
