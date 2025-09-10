# week2/day6_rsi_strategy.py
import os
import glob
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from week2.day8_signal_generator import save_signal

# Paths
INDICATOR_DIR = os.path.join("output", "indicators")
SIGNAL_DIR    = os.path.join("output", "signals")
PLOT_DIR      = os.path.join("output", "plots")
os.makedirs(SIGNAL_DIR, exist_ok=True)
os.makedirs(PLOT_DIR, exist_ok=True)


def _ensure_datetime_index(df: pd.DataFrame) -> pd.DataFrame:
    """Ensure dataframe has a proper datetime index and UTC tz."""
    df = df.copy()
    # Try common datetime column names
    for col in ["datetime", "Datetime", "date", "Date", "timestamp", "Timestamp"]:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors="coerce", utc=True)
            df = df.dropna(subset=[col]).set_index(col)
            break
    else:
        # Try parsing the index
        try:
            df.index = pd.to_datetime(df.index, errors="raise", utc=True)
        except Exception:
            # fallback: synthetic hourly index (safe default)
            df.index = pd.date_range(start="2020-01-01", periods=len(df), freq="h", tz="UTC")

    # de-duplicate and sort
    df = df.loc[~df.index.duplicated(keep="last")]
    df = df.sort_index()
    if df.index.tz is None:
        df.index = df.index.tz_localize("UTC")
    else:
        df.index = df.index.tz_convert("UTC")
    df.index.name = "datetime"
    return df


def _norm_cols(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = [str(c).strip().lower() for c in df.columns]
    return df


def _pick_close_column(df: pd.DataFrame) -> str:
    """Return a column name for the close/price value."""
    candidates = ["close", "adj_close", "close_price", "price", "closevalue", "c"]
    for c in candidates:
        if c in df.columns:
            return c
    # fallback if ohlcv exist
    if {"open", "high", "low", "close"}.issubset(set(df.columns)):
        return "close"
    raise ValueError(f"Missing close column. Available: {df.columns.tolist()}")


def rsi(close: pd.Series, length: int = 14) -> pd.Series:
    """Wilder's RSI implementation, returns values in 0..100."""
    close = close.astype(float)
    delta = close.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)

    avg_gain = gain.ewm(alpha=1/length, adjust=False, min_periods=length).mean()
    avg_loss = loss.ewm(alpha=1/length, adjust=False, min_periods=length).mean()

    rs = avg_gain / avg_loss.replace({0: np.nan})
    rsi_vals = 100 - (100 / (1 + rs))
    return rsi_vals.clip(0, 100)


def generate_rsi_signals(df: pd.DataFrame, length=14, low=30, high=70):
    """Compute RSI over full DF and generate signals for every row.
    Returns a DataFrame (index=datetime) with columns: price, rsi, signal, signal_value.
    """
    df = _norm_cols(_ensure_datetime_index(df)).copy()
    close_col = _pick_close_column(df)

    # Use existing rsi column if present and valid
    rsi_series = None
    for cand in ["rsi_14", "rsi14", "rsi"]:
        if cand in df.columns and df[cand].notna().any():
            rsi_series = df[cand].astype(float)
            break
    if rsi_series is None:
        rsi_series = rsi(df[close_col], length)

    # crossovers
    cross_up = (rsi_series.shift(1) < low) & (rsi_series >= low)
    cross_dn = (rsi_series.shift(1) > high) & (rsi_series <= high)

    signals = pd.DataFrame(index=df.index)
    signals["price"] = df[close_col].astype(float)
    signals["rsi"] = rsi_series
    signals["signal"] = np.where(cross_up, "BUY", np.where(cross_dn, "SELL", np.nan))
    signals["signal_value"] = np.where(signals["signal"] == "BUY", 1,
                                np.where(signals["signal"] == "SELL", -1, 0))
    return signals


def plot_rsi_dashboard(df: pd.DataFrame, rsi_series: pd.Series, signals: pd.DataFrame, symbol: str):
    """Plot price + RSI with correct datetime x-axis (robust)."""
    df = df.copy()
    df = _norm_cols(_ensure_datetime_index(df))

    # Ensure 'close' exists
    close_col = _pick_close_column(df)
    if close_col != "close":
        df = df.rename(columns={close_col: "close"})

    # align rsi
    df["rsi"] = rsi_series.reindex(df.index).astype(float)

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 8), sharex=True)

    # Price
    ax1.plot(df.index, df["close"], label="Close Price", linewidth=1)
    if not signals.empty:
        buys = signals[signals["signal"] == "BUY"]
        sells = signals[signals["signal"] == "SELL"]
        ax1.scatter(buys.index, buys["price"], marker="^", label="BUY", s=60)
        ax1.scatter(sells.index, sells["price"], marker="v", label="SELL", s=60)
    ax1.set_ylabel("Price")
    ax1.set_title(f"{symbol} Price with RSI Buy/Sell Signals")
    ax1.legend(loc="best")
    ax1.grid(True, linestyle="--", alpha=0.4)

    # RSI
    ax2.plot(df.index, df["rsi"], label="RSI", linewidth=1)
    ax2.axhline(30, color="green", linestyle="--", label="RSI 30")
    ax2.axhline(70, color="red", linestyle="--", label="RSI 70")
    ax2.set_ylabel("RSI")
    ax2.set_title("Relative Strength Index")
    ax2.legend(loc="best")
    ax2.grid(True, linestyle="--", alpha=0.4)

    fig.autofmt_xdate()
    plt.tight_layout()
    out_path = os.path.join(PLOT_DIR, f"{symbol}_rsi_dashboard.png")
    plt.savefig(out_path, dpi=120)
    plt.close()
    print(f"📊 Saved RSI dashboard plot -> {out_path}")


def main():
    pattern = os.path.join(INDICATOR_DIR, "*_indicators.csv")
    files = glob.glob(pattern)
    if not files:
        print(f"No indicator CSVs found in {INDICATOR_DIR}")
        return

    for fpath in files:
        try:
            df = pd.read_csv(fpath, low_memory=False)
        except Exception as e:
            print(f"❌ Failed to read {fpath}: {e}")
            continue

        try:
            signals = generate_rsi_signals(df)
        except Exception as e:
            print(f"❌ RSI generation error for {fpath}: {e}")
            continue

        base = os.path.basename(fpath).replace("_indicators.csv", "")
        out_path = os.path.join(SIGNAL_DIR, f"{base}_rsi_signals.csv")

        # Save full series (every row)
        out_df = signals.reset_index().rename(columns={"index": "datetime"})
        out_df["datetime"] = pd.to_datetime(out_df["datetime"], utc=True)
        out_df.to_csv(out_path, index=False)
        print(f"✅ Saved RSI signals to {out_path}")

        # Print a brief summary
        total_signals = int((out_df["signal"].notna()).sum())
        print(f"Total signals: {total_signals}")
        if total_signals:
            print(out_df[out_df["signal"].notna()].head(10))

        # For plotting, we need full df with rsi series aligned
        df_plot = _norm_cols(_ensure_datetime_index(df))
        # rename close column if needed
        close_col = _pick_close_column(df_plot)
        if close_col != "close":
            df_plot = df_plot.rename(columns={close_col: "close"})
        rsi_series = signals["rsi"]
        plot_rsi_dashboard(df_plot, rsi_series, signals[signals["signal"].notna()], base)


if __name__ == "__main__":
    main()
