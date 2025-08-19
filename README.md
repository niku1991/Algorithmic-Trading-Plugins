# Bitget Futures AI Trading Bot

This project provides a **proof-of-concept** AI-powered trading bot capable of fetching market data from Bitget Futures, training an LSTM model to predict the next candle close, and executing trades based on those predictions.

---

## Features

1. **Bitget REST API wrapper** – minimal and dependency-free.
2. **Historical data fetcher** – saves candles to CSV for offline analysis.
3. **LSTM training script** – builds a price-prediction model with TensorFlow.
4. **Prediction-driven trading bot** – generates LONG / SHORT / HOLD signals and (optionally) places orders.

> ⚠️  This repository is for educational purposes. Cryptocurrency futures trading involves substantial risk. There is **no guarantee of profit** – use at your own discretion.

---

## Quick Start

```bash
# 1. Install deps
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# 2. Configure API keys (create a .env file)
export BITGET_API_KEY=...  # or use a .env file
export BITGET_API_SECRET=...
export BITGET_API_PASSPHRASE=...

# 3. Fetch historical data
python data_fetcher.py

# 4. Train the model (uses the CSV saved above)
python -c "import model; model.train_model('BTCUSDT_60.csv')"

# 5. Run the bot once (demo)
python trading_bot.py
```

---

## Next Steps

* Expand the Bitget API wrapper to cover websockets and order management.
* Improve the ML pipeline (feature engineering, hyperparameter tuning, walk-forward validation).
* Add backtesting, risk management, and live monitoring dashboards.
* Containerize and deploy to cloud for 24/7 operation.
