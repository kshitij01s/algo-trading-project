import sqlalchemy
print(sqlalchemy.__version__)
# utils/db.py
import pandas as pd
from sqlalchemy import create_engine
from config import MYSQL_URI

_engine = None

def get_engine():
    global _engine
    if _engine is None:
        _engine = create_engine(MYSQL_URI, future=True)
    return _engine

def save_ohlcv_df(df: pd.DataFrame, table_name: str, if_exists="replace"):
    """
    df: DataFrame with datetime column 'datetime' or index
    table_name: desired SQL table name
    """
    engine = get_engine()
    # ensure datetime column exists and is datetime dtype
    if df.index.name is None:
        if "datetime" in df.columns:
            df = df.set_index(pd.to_datetime(df["datetime"]))
        else:
            df.index = pd.to_datetime(df.index)
    df = df.reset_index().rename(columns={"index": "datetime"})
    df.to_sql(table_name, engine, if_exists=if_exists, index=False, chunksize=500)
    return True

def append_signals(df_signals: pd.DataFrame, table_name="signals"):
    engine = get_engine()
    df_signals.to_sql(table_name, engine, if_exists="append", index=False, chunksize=500)
    return True
