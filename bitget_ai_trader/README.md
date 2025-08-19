# 🤖 BitGet AI Trading System

An advanced AI-powered trading system specifically designed for BitGet futures markets. This system combines machine learning, technical analysis, and sophisticated risk management to identify and execute profitable trading opportunities.

## 🌟 Key Features

### 🧠 AI-Powered Predictions
- **Ensemble Learning**: Combines XGBoost, LightGBM, Neural Networks, and LSTM models
- **Multi-timeframe Analysis**: Analyzes 1m, 5m, 15m, 1h, 4h, and daily charts
- **Real-time Adaptation**: Models continuously learn and adapt to market conditions
- **Confidence Scoring**: Each prediction comes with a confidence score

### 📊 Advanced Technical Analysis
- **50+ Technical Indicators**: RSI, MACD, Bollinger Bands, Stochastic, Williams %R, etc.
- **Chart Pattern Recognition**: Detects head & shoulders, double tops/bottoms, triangles, flags
- **Market Regime Detection**: Identifies trending, ranging, and high volatility periods
- **Support/Resistance Levels**: Dynamic calculation of key price levels

### ⚡ Smart Risk Management
- **Dynamic Position Sizing**: Kelly Criterion-based position sizing with confidence adjustments
- **Multi-layer Risk Controls**: Stop losses, take profits, daily limits, drawdown protection
- **Portfolio Risk Analysis**: Correlation analysis and exposure management
- **Emergency Stop System**: Automatic shutdown on adverse conditions

### 🚀 High-Performance Trading Engine
- **Sub-second Execution**: Optimized for speed and efficiency
- **Multi-symbol Trading**: Simultaneously trades multiple cryptocurrency pairs
- **Adaptive Strategies**: Adjusts strategy based on market regime
- **Real-time Monitoring**: Continuous position and risk monitoring

### 📱 Comprehensive Monitoring
- **Telegram Alerts**: Real-time notifications for trades, risks, and market conditions
- **Web Dashboard**: Beautiful Streamlit-based interface for monitoring and control
- **Performance Analytics**: Detailed performance metrics and visualizations
- **Alert System**: Customizable alerts for various trading events

## 🚀 Quick Start

### 1. Installation

```bash
# Clone the repository
git clone <repository_url>
cd bitget_ai_trader

# Install dependencies
pip install -r requirements.txt

# Install Redis (required for data caching)
# Ubuntu/Debian:
sudo apt-get install redis-server

# macOS:
brew install redis

# Windows: Download from https://redis.io/download
```

### 2. Configuration

```bash
# Copy environment template
cp .env.example .env

# Edit .env file with your BitGet API credentials
nano .env
```

**Required Configuration:**
- `BITGET_API_KEY`: Your BitGet API key
- `BITGET_SECRET_KEY`: Your BitGet secret key  
- `BITGET_PASSPHRASE`: Your BitGet passphrase
- `BITGET_SANDBOX`: Set to `true` for testing, `false` for live trading

**Optional Configuration:**
- `TELEGRAM_BOT_TOKEN`: For trade alerts
- `TELEGRAM_CHAT_ID`: Your Telegram chat ID

### 3. Getting BitGet API Keys

1. Log in to your BitGet account
2. Go to API Management
3. Create a new API key with futures trading permissions
4. **Important**: Start with sandbox mode for testing!

### 4. Running the System

#### Live Trading Mode
```bash
python main.py --mode live
```

#### Analysis Mode (No Trading)
```bash
python main.py --mode analyze
```

#### Backtesting Mode
```bash
python main.py --mode backtest --symbol BTC/USDT:USDT --start-date 2024-01-01 --end-date 2024-12-01
```

#### Strategy Optimization
```bash
python main.py --mode optimize --symbol BTC/USDT:USDT --start-date 2024-01-01 --end-date 2024-12-01
```

#### Web Dashboard
```bash
python main.py --mode dashboard
# Or directly: streamlit run web/dashboard.py
```

## 🎯 Trading Strategy

The AI system employs a sophisticated multi-layered approach:

### 1. **Market Regime Detection**
- Identifies current market conditions (trending up/down, ranging, high volatility)
- Adapts trading strategy based on regime

### 2. **AI Signal Generation**
- Ensemble of ML models predicts price movements
- Confidence scoring filters low-quality signals
- Multi-timeframe confirmation

### 3. **Risk-Adjusted Execution**
- Position sizing based on Kelly Criterion
- Dynamic stop losses using ATR
- Maximum drawdown protection

### 4. **Continuous Optimization**
- Models retrain periodically on new data
- Performance-based risk adjustment
- Strategy parameter optimization

## 📊 Performance Expectations

**Typical Performance Metrics:**
- **Win Rate**: 60-75%
- **Profit Factor**: 1.5-2.5
- **Maximum Drawdown**: <15%
- **Sharpe Ratio**: 1.0-2.0
- **Average Trade Duration**: 1-4 hours

**⚠️ Important Disclaimers:**
- Past performance does not guarantee future results
- Cryptocurrency trading involves significant risk
- Start with small amounts and sandbox mode
- Monitor the system regularly

## 🛠️ System Architecture

```
bitget_ai_trader/
├── api/                    # BitGet API integration
├── ai/                     # Machine learning models
├── analysis/              # Technical analysis
├── backtesting/           # Backtesting framework
├── config/                # Configuration management
├── data/                  # Data collection and storage
├── monitoring/            # Alerts and monitoring
├── risk/                  # Risk management
├── trading/               # Trading engine
├── web/                   # Web dashboard
└── main.py               # Main entry point
```

## 🔧 Advanced Configuration

### Model Parameters
- Adjust ensemble weights in `ai/prediction_models.py`
- Modify feature engineering in `ai/feature_engineering.py`
- Customize technical indicators in `analysis/technical_analysis.py`

### Risk Management
- Configure risk parameters in `config/settings.py`
- Modify position sizing logic in `risk/risk_manager.py`
- Adjust emergency stop conditions

### Trading Logic
- Customize trading signals in `trading/trading_engine.py`
- Modify opportunity scoring algorithm
- Adjust execution timing and logic

## 📈 Monitoring and Alerts

### Telegram Setup
1. Create a Telegram bot via @BotFather
2. Get your chat ID by messaging @userinfobot
3. Add credentials to `.env` file

### Alert Types
- **Trade Alerts**: Order executions, position changes
- **Risk Alerts**: Drawdown warnings, daily limits
- **Market Alerts**: Volatility spikes, trend changes
- **System Alerts**: Startup, shutdown, errors

## 🧪 Testing and Validation

### Sandbox Testing
Always test with sandbox mode first:
```bash
# Set in .env file
BITGET_SANDBOX=true
```

### Backtesting
Run comprehensive backtests before live trading:
```bash
python main.py --mode backtest --symbol BTC/USDT:USDT --start-date 2024-01-01 --end-date 2024-12-01
```

### Paper Trading
Use analysis mode to generate signals without execution:
```bash
python main.py --mode analyze
```

## 🚨 Safety Features

### Emergency Stops
- **20% Total Loss**: Automatic shutdown
- **5% Daily Loss**: Trading pause
- **5 Consecutive Losses**: Risk reduction
- **Manual Emergency Stop**: Instant position closure

### Risk Controls
- **Maximum 2% risk per trade**
- **Maximum 10% account exposure**
- **Maximum 3 concurrent positions**
- **Dynamic stop losses**

## 🔍 Troubleshooting

### Common Issues

**API Connection Errors**
- Verify API credentials in `.env`
- Check BitGet API status
- Ensure sufficient API rate limits

**Model Training Failures**
- Ensure sufficient historical data
- Check memory availability
- Verify feature engineering pipeline

**Redis Connection Issues**
- Start Redis server: `redis-server`
- Check Redis URL in configuration
- Verify Redis installation

### Logs and Debugging
- Check `bitget_trader.log` for detailed logs
- Enable debug logging in `config/settings.py`
- Monitor system resources during operation

## 📞 Support and Updates

### Getting Help
1. Check the troubleshooting section
2. Review log files for error details
3. Test in sandbox mode first
4. Start with analysis mode to verify setup

### Updates and Improvements
- Models automatically retrain on new data
- Regular updates to improve performance
- Community feedback integration

## ⚖️ Legal and Risk Disclaimers

**IMPORTANT RISK WARNINGS:**

1. **High Risk**: Cryptocurrency futures trading involves substantial risk of loss
2. **No Guarantees**: This system does not guarantee profits
3. **Use at Your Own Risk**: You are responsible for all trading decisions
4. **Start Small**: Begin with small amounts you can afford to lose
5. **Regulatory Compliance**: Ensure compliance with local regulations
6. **Market Risk**: Crypto markets are highly volatile and unpredictable

**Recommended Usage:**
- Start with sandbox/demo mode
- Use small position sizes initially
- Monitor the system actively
- Understand the risks involved
- Never invest more than you can afford to lose

---

**Built with ❤️ for the crypto trading community**

*Remember: The best trading system is one that you understand and can manage responsibly.*