import os
import pandas as pd
import matplotlib.pyplot as plt

# Paths
DATA_DIR = "output/csv"
SIGNAL_DIR = "output/signals"
PLOT_DIR = "output/plots"

os.makedirs(PLOT_DIR, exist_ok=True)

def load_csv(filepath, is_signals=False):
    print(f"\nLoading {filepath}")
    
    if is_signals:
        # signals should only have 1 header row
        df = pd.read_csv(filepath, index_col=0, parse_dates=True)
    else:
        # indicators may have 2 header rows
        df = pd.read_csv(filepath, index_col=0, parse_dates=True, header=[0,1])
        df.columns = [col[0].lower() for col in df.columns]  # take first level (Close, High, Low...)

    print("Columns:", df.columns.tolist())
    print(df.head(5))
    return df

def plot_dashboard(indicators, signals, symbol, output_dir):
    # Determine if RSI exists
    has_rsi = "rsi_14" in signals.columns or "rsi" in indicators.columns
    n_subplots = 3 if has_rsi else 2

    fig, axes = plt.subplots(n_subplots, 1, figsize=(14, 10), sharex=True)
    
    # --- Price chart with SMA/EMA ---
    ax1 = axes[0]
    ax1.plot(indicators.index, indicators["close"], label="Close Price", color="black")

    # SMA/EMA
    for col in indicators.columns:
        if "sma" in col or "ema" in col:
            ax1.plot(indicators.index, indicators[col], label=col.upper())

    # Buy/Sell signals
    if "signal" in signals.columns:
        buy_signals = signals[signals["signal"] == 1]
        sell_signals = signals[signals["signal"] == -1]

        ax1.scatter(buy_signals.index, indicators.loc[buy_signals.index, "close"],
                    marker="^", color="green", label="Buy Signal", alpha=1)
        ax1.scatter(sell_signals.index, indicators.loc[sell_signals.index, "close"],
                    marker="v", color="red", label="Sell Signal", alpha=1)

    ax1.set_title(f"{symbol} Price with SMA/EMA and Buy/Sell Signals")
    ax1.set_ylabel("Price")
    ax1.legend(loc="upper left")

    # --- Volume chart ---
    ax2 = axes[1]
    ax2.bar(indicators.index, indicators["volume"], label="Volume", color="gray")
    ax2.set_ylabel("Volume")
    ax2.legend(loc="upper left")

    # --- RSI chart if exists ---
    if has_rsi:
        ax3 = axes[2]
        if "rsi_14" in signals.columns:
            ax3.plot(signals.index, signals["rsi_14"], label="RSI_14", color="blue")
        elif "rsi" in indicators.columns:
            ax3.plot(indicators.index, indicators["rsi"], label="RSI", color="blue")
        ax3.axhline(70, color="red", linestyle="--")
        ax3.axhline(30, color="green", linestyle="--")
        ax3.set_ylabel("RSI")
        ax3.set_xlabel("Datetime")
        ax3.legend(loc="upper left")
    else:
        axes[-1].set_xlabel("Datetime")

    plt.tight_layout()
    filepath = os.path.join(output_dir, f"{symbol}_dashboard.png")
    plt.savefig(filepath)
    plt.show()
    plt.close()
    print(f"Saved plot -> {filepath}")

def visualize_all():
    symbol = "AAPL"
    indicators_file = os.path.join(DATA_DIR, f"{symbol}_1h_indicators.csv")
    signals_file = os.path.join(SIGNAL_DIR, f"{symbol}_1h_signals.csv")

    indicators_df = load_csv(indicators_file)
    signals_df = load_csv(signals_file, is_signals=True)

    plot_dashboard(indicators_df, signals_df, symbol, PLOT_DIR)

if __name__ == "__main__":
    visualize_all()
