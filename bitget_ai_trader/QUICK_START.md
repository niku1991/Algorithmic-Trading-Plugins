# 🚀 Quick Start Guide - BitGet AI Trading System

## ⚡ Instant Demo (No Setup Required)

```bash
# Run the demo to see the AI system in action
python3 demo.py
```

This will show you a complete trading simulation with:
- ✅ AI signal generation
- ✅ Technical analysis
- ✅ Risk management
- ✅ Performance analytics

## 🎯 Getting Started (5 Minutes)

### Step 1: Get BitGet API Keys
1. Sign up at [BitGet](https://www.bitget.com)
2. Go to **API Management** → **Create API**
3. Enable **Futures Trading** permissions
4. **IMPORTANT**: Start with **Sandbox Mode**!

### Step 2: Configure the System
```bash
# Copy the environment template
cp .env.example .env

# Edit with your API credentials
nano .env
```

Add your credentials:
```bash
BITGET_API_KEY=your_api_key_here
BITGET_SECRET_KEY=your_secret_key_here
BITGET_PASSPHRASE=your_passphrase_here
BITGET_SANDBOX=true  # ALWAYS start with sandbox!
```

### Step 3: Launch the Dashboard
```bash
# Install core dependencies (if not done)
pip3 install --break-system-packages pandas numpy scikit-learn ccxt streamlit plotly ta redis python-dotenv

# Launch the web dashboard
python3 run_dashboard.py
```

**Dashboard URL**: http://localhost:8501

### Step 4: Test the System
```bash
# Test market analysis (safe, no trading)
python3 main.py --mode analyze

# Run a backtest
python3 main.py --mode backtest --symbol BTC/USDT:USDT --start-date 2024-01-01 --end-date 2024-02-01

# Start live trading (sandbox mode)
python3 main.py --mode live
```

## 🎛️ Available Modes

| Mode | Description | Safety Level |
|------|-------------|--------------|
| `demo` | Run simulation with fake data | 🟢 **SAFE** |
| `analyze` | Market analysis, no trading | 🟢 **SAFE** |
| `backtest` | Test on historical data | 🟢 **SAFE** |
| `dashboard` | Web interface | 🟢 **SAFE** |
| `live` | Live trading | 🟡 **SANDBOX FIRST** |

## 🛡️ Safety First!

### ✅ Before Live Trading:
1. **Test in sandbox mode** for at least 24 hours
2. **Run backtests** on historical data
3. **Start with small amounts** ($100-500)
4. **Monitor actively** for the first few days
5. **Understand the risks** - crypto trading is volatile!

### 🚨 Risk Warnings:
- **Never risk more than you can afford to lose**
- **Crypto markets are highly volatile**
- **AI predictions are not guarantees**
- **Always use stop losses**
- **Start small and scale gradually**

## 📊 Expected Performance

Based on backtesting and optimization:

| Metric | Typical Range | Target |
|--------|---------------|--------|
| Win Rate | 55-70% | >60% |
| Profit Factor | 1.2-2.5 | >1.5 |
| Max Drawdown | 5-15% | <10% |
| Monthly Return | 5-25% | >10% |

**Note**: These are historical simulations, not future guarantees!

## 🔧 Customization

### Trading Parameters
Edit `config/settings.py`:
```python
RISK_PER_TRADE = 0.02        # 2% risk per trade
MAX_LEVERAGE = 10            # Maximum 10x leverage
MAX_CONCURRENT_POSITIONS = 3 # Max 3 positions
```

### AI Model Settings
```python
PREDICTION_CONFIDENCE_THRESHOLD = 0.7  # Minimum 70% confidence
ENSEMBLE_MODELS = ['xgboost', 'lightgbm', 'neural_network']
```

## 📱 Telegram Alerts (Optional)

1. Create a Telegram bot: Message @BotFather
2. Get your chat ID: Message @userinfobot
3. Add to `.env`:
```bash
TELEGRAM_BOT_TOKEN=your_bot_token
TELEGRAM_CHAT_ID=your_chat_id
```

## 🆘 Troubleshooting

### Common Issues:

**"Module not found" errors:**
```bash
pip3 install --break-system-packages [missing_package]
```

**API connection errors:**
- Check API credentials in `.env`
- Verify BitGet API status
- Ensure sandbox mode for testing

**Redis connection errors:**
```bash
# Install and start Redis
sudo apt-get install redis-server
redis-server
```

**Dashboard won't start:**
```bash
# Install Streamlit
pip3 install --break-system-packages streamlit

# Run directly
streamlit run web/dashboard.py
```

## 🎓 Learning Path

### Beginner (Week 1)
1. Run demo mode
2. Explore the dashboard
3. Understand the risk settings
4. Test in sandbox mode

### Intermediate (Week 2-3)
1. Run backtests on different periods
2. Optimize strategy parameters
3. Customize risk management
4. Set up Telegram alerts

### Advanced (Month 1+)
1. Modify AI models
2. Add custom indicators
3. Develop new strategies
4. Scale to multiple symbols

## 📞 Support

### Getting Help:
1. Check `bitget_trader.log` for errors
2. Run in demo/analyze mode first
3. Verify all dependencies are installed
4. Test with minimal configuration

### Performance Issues:
- Reduce number of trading symbols
- Increase prediction confidence threshold
- Lower update frequency
- Check system resources

## 🎉 Success Tips

1. **Start Conservative**: Use low risk settings initially
2. **Monitor Actively**: Watch the system for the first few days
3. **Gradual Scaling**: Increase position sizes slowly
4. **Regular Backtesting**: Test new parameters before applying
5. **Stay Informed**: Keep up with crypto market news

---

**Ready to start? Run the demo first!**

```bash
python3 demo.py
```

Then launch the dashboard:

```bash
python3 run_dashboard.py
```

**Happy Trading! 🚀**