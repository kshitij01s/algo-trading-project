import pandas as pd
import os
import glob

# Input/Output folders
IND_DIR = "output/indicators"
SIG_DIR = "output/signals"
os.makedirs(SIG_DIR, exist_ok=True)

def generate_signals(ind_file):
    """Load indicators CSV and generate buy/sell signals."""
    print(f"Processing {ind_file}...")

    # Load indicators
    df = pd.read_csv(ind_file, index_col=0, parse_dates=True)
    df.columns = df.columns.str.lower()  # normalize case
    print(f"Loaded {len(df)} rows, columns: {list(df.columns)}")

    # --- Handle different column naming styles ---
    rename_map = {}
    if "ema_20" in df.columns: rename_map["ema_20"] = "ema20"
    if "sma_20" in df.columns: rename_map["sma_20"] = "sma20"
    if "rsi_14" in df.columns: rename_map["rsi_14"] = "rsi"
    df = df.rename(columns=rename_map)

    # --- Safety check ---
    required = ["close", "ema20"]
    for col in required:
        if col not in df.columns:
            raise ValueError(f"Missing required column '{col}' in {ind_file}. Found: {df.columns}")

    # --- Signal rules ---
    df["signal"] = 0
    df.loc[df["close"] > df["ema20"], "signal"] = 1   # Buy
    df.loc[df["close"] < df["ema20"], "signal"] = -1  # Sell

    # Save signals
    base = os.path.basename(ind_file).replace("_indicators.csv", "_signals.csv")
    out_file = os.path.join(SIG_DIR, base)
    df.to_csv(out_file)
    print(f"✅ Saved signals to {out_file}\n")

def main():
    files = glob.glob(os.path.join(IND_DIR, "*_indicators.csv"))
    if not files:
        print("⚠️ No indicators files found. Run day3 first.")
        return
    for f in files:
        generate_signals(f)

if __name__ == "__main__":
    main()
