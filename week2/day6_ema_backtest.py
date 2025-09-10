import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

# -----------------------------
# Paths
# -----------------------------
signals_path = Path("output/signals")        # Day 5 signals folder
backtest_path = Path("output/backtest")      # Folder to save backtest results
backtest_path.mkdir(parents=True, exist_ok=True)

# -----------------------------
# Function to backtest EMA strategy
# -----------------------------
def ema_backtest(file_path):
    try:
        # Load Day 5 signals
        df = pd.read_csv(file_path, index_col=0, parse_dates=True)
        
        # Ensure required columns exist
        if 'close' not in df.columns or 'signal' not in df.columns:
            print(f"Skipping {file_path.name}: missing 'close' or 'signal'")
            return
        
        # Calculate strategy returns
        df['strategy_returns'] = df['close'].pct_change() * df['signal']
        
        # Calculate cumulative returns
        df['cumulative_returns'] = (1 + df['strategy_returns']).cumprod()
        
        # Plot cumulative returns
        plt.figure(figsize=(12,6))
        plt.plot(df['cumulative_returns'], label=f"{file_path.stem} EMA Strategy")
        plt.title(f"EMA Strategy Backtest: {file_path.stem}")
        plt.xlabel("Date")
        plt.ylabel("Cumulative Returns")
        plt.legend()
        plt.grid(True)
        plt.tight_layout()
        plt.show()
        
        # Save backtest results
        out_file = backtest_path / f"{file_path.stem}_backtest.csv"
        df.to_csv(out_file)
        print(f"Processed {file_path.name} -> {out_file.name}")
    
    except Exception as e:
        print(f"Error processing {file_path.name}: {e}")

# -----------------------------
# Loop through all signal files
# -----------------------------
signal_files = signals_path.glob("*_signals.csv")

for file in signal_files:
    ema_backtest(file)
