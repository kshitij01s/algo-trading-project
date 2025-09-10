# 📊 Final Demo – Algo Trading Project (Day 12–13)

## 🚀 Project Goal
The goal of this 2-week internship project was to build an **Algo Trading System** from scratch:

1. Fetch historical + live market data from TradingView  
2. Apply indicators (EMA, RSI)  
3. Implement strategies (EMA crossover, RSI thresholds)  
4. Generate buy/sell signals  
5. Save signals into CSV + Database  
6. Automate the bot to run continuously  
7. Record final demo with explanations  

---

## 🔄 Full Pipeline

### 1. Fetch Data
- Used `tvDatafeed` library to fetch OHLCV data (Open, High, Low, Close, Volume).  
- Data saved into `output/csv/`.  

📸 *Screenshot: `docs/screenshots/fetch_data.png`*

---

### 2. Apply Indicators
- EMA (20, 50) applied using `pandas_ta.ema()`  
- RSI (14) applied using `pandas_ta.rsi()`  
- Results validated with TradingView charts.  

📸 *Screenshot: `docs/screenshots/ema_vs_tv.png`*  
📸 *Screenshot: `docs/screenshots/rsi_vs_tv.png`*

---

### 3. Strategies Implemented

#### Strategy 1: EMA Crossover
- **BUY** → EMA(20) crosses above EMA(50)  
- **SELL** → EMA(20) crosses below EMA(50)  

📸 *Screenshot: `docs/screenshots/ema_strategy_signals.png`*

#### Strategy 2: RSI Thresholds
- **BUY** → RSI < 30 (oversold)  
- **SELL** → RSI > 70 (overbought)  

📸 *Screenshot: `docs/screenshots/rsi_strategy_signals.png`*

---

### 4. Signal Generator
- Signals generated in JSON format:  

```json
{
  "symbol": "AAPL",
  "strategy": "EMA_Crossover",
  "signal": "BUY",
  "time": "2025-09-09 14:00:00"
}
