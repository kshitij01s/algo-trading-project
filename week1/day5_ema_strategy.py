import pandas as pd
import numpy as np
import os
import glob

# -------------------------------------------------
# Helpers
# -------------------------------------------------
def _norm_cols(df: pd.DataFrame) -> pd.DataFrame:
    """Normalize column names (lowercase, stripped)."""
    df.columns = df.columns.str.strip().str.lower()
    return df


def _ensure_datetime_index(df: pd.DataFrame) -> pd.DataFrame:
    """Ensure index is datetime if possible."""
    if not isinstance(df.index, pd.DatetimeIndex):
        try:
            df.index = pd.to_datetime(df.index)
        except Exception:
            pass
    return df

# -------------------------------------------------
# Strategy: EMA cross
# -------------------------------------------------
def generate_ema_signals(df: pd.DataFrame, short=12, long=26):
    df = _norm_cols(_ensure_datetime_index(df)).copy()

    # Ensure 'close' exists
    if "close" not in df.columns:
        for alt in ["adj close", "adjusted close", "closing price", "price"]:
            if alt in df.columns:
                df["close"] = df[alt]
                break

    if "close" not in df.columns:
        raise ValueError(f"Missing 'close' column. Found: {df.columns.tolist()}")

    df["close"] = pd.to_numeric(df["close"], errors="coerce")
    df = df.dropna(subset=["close"])

    # Calculate EMAs
    df["ema_short"] = df["close"].ewm(span=short, adjust=False).mean()
    df["ema_long"] = df["close"].ewm(span=long, adjust=False).mean()

    above = df["ema_short"] > df["ema_long"]

    cross_up = (above) & (~above.shift(1).fillna(False).infer_objects(copy=False))
    cross_down = (~above) & (above.shift(1).fillna(False).infer_objects(copy=False))


    df["signal"] = 0
    df.loc[cross_up, "signal"] = 1
    df.loc[cross_down, "signal"] = -1

    return df

# -------------------------------------------------
# New wrapper for automation (Day10)
# -------------------------------------------------
def generate_signals(df: pd.DataFrame):
    """
    Returns tuple: (full df, signals df)
    """
    df = generate_ema_signals(df)
    signals_df = df[df["signal"] != 0][["signal"]].copy()
    signals_df["price"] = df.loc[signals_df.index, "close"]
    return df, signals_df

# -------------------------------------------------
# Main processing loop
# -------------------------------------------------
def main():
    input_folder = "output/indicators"
    output_folder = "output/signals"
    os.makedirs(output_folder, exist_ok=True)

    for filepath in glob.glob(os.path.join(input_folder, "*.csv")):
        try:
            df = pd.read_csv(filepath, index_col=0, parse_dates=True)
            df = _norm_cols(df)

            for col in ["open", "high", "low", "close", "adj close", "volume"]:
                if col in df.columns:
                    df[col] = pd.to_numeric(df[col], errors="coerce")

            if "close" in df.columns:
                df = df.dropna(subset=["close"])

            # Run strategy
            signals = generate_ema_signals(df)

            # Save
            fname = os.path.basename(filepath).replace("_indicators", "_signals")
            outpath = os.path.join(output_folder, fname)
            signals.to_csv(outpath)
            print(f"Processed {filepath} -> {outpath}")

        except Exception as e:
            print(f"Error processing {filepath}: {e}")

if __name__ == "__main__":
    main()
