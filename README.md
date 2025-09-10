# 📊 Algo Trading Project (Final Demo)

## 🚀 Features
- Fetch historical + live data from TradingView
- Apply indicators (EMA, RSI) with pandas-ta
- Implement trading strategies:
  - EMA Crossover
  - RSI Strategy
- Generate buy/sell signals
- Save signals to CSV + DB (MySQL/Redis/SQLite)
- Automate bot with schedule
- Full demo pipeline (Day 12–13)

## 📅 Timeline
- **Day 1–2:** Setup & Data Fetching
- **Day 3–4:** Indicators (EMA, RSI)
- **Day 5:** Strategy 1 (EMA Crossover)
- **Day 6–7:** Strategy 2 (RSI)
- **Day 8–9:** Signal Generator + DB Save
- **Day 10–11:** Automation
- **Day 12–13:** Final Demo

## ⚙️ Setup
1. Clone repo  
   ```bash
   git clone https://github.com/your-username/algo-trading-project.git
   cd algo-trading-project


1. Install dependencies:
pip install -r requirements.txt


2. Edit `config.py` with MySQL and Redis credentials.

3. Week 1:
- Fetch historical: `python week1/day1_data_fetch.py`
- Save to MySQL: `python week1/day2_store_data.py`
- Compute indicators: `python week1/day3_indicators.py`
- EMA backtest signals: `python week1/day5_ema_strategy.py`

4. Week 2:
- RSI strategy: `python week2/day6_rsi_strategy.py`
- Generate/publish signals: `python week2/day8_signal_generator.py`
- Automation (run for 10-15 minutes): `python week2/day10_automation.py`
- Final pipeline demo: `python week2/final_demo.py`


📂 Final Project Structure 
Algo_Trading_Project/
│   requirements.txt
│   README.md
│   .gitignore
│
├── week1/
│   day1_fetch_data.py
│   day2_save_data.py
│   day3_ema.py
│   day4_rsi.py
│   day5_ema_strategy.py
│   day6_rsi_strategy.py
│
├── week2/
│   day7_rsi_backtest.py
│   day8_signal_generator.py
│   day9_db_save.py
│   day10_scheduler.py
│   day11_auto_bot.py
│   day12_13_final_demo.md   # explanation + screenshots
│
├── output/
│   csv/        # Saved OHLCV + indicator CSVs
│   signals/    # Signal files (EMA/RSI strategies)
│   logs/       # Bot run logs
│
└── docs/
    strategy_explanations.md
    screenshots/


📸 Deliverables

*Screenshots of indicators vs TradingView

*Signal CSVs

*DB logs

*Final demo document: week2/day12_13_final_demo.md