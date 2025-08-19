import os
from dotenv import load_dotenv
from typing import Dict, Any

load_dotenv()

class Config:
    # BitGet API Configuration
    BITGET_API_KEY = os.getenv('BITGET_API_KEY', '')
    BITGET_SECRET_KEY = os.getenv('BITGET_SECRET_KEY', '')
    BITGET_PASSPHRASE = os.getenv('BITGET_PASSPHRASE', '')
    BITGET_SANDBOX = os.getenv('BITGET_SANDBOX', 'false').lower() == 'true'
    
    # Trading Configuration
    DEFAULT_SYMBOL = 'BTC/USDT:USDT'
    DEFAULT_TIMEFRAME = '1m'
    MAX_POSITION_SIZE = 0.1  # 10% of account balance
    RISK_PER_TRADE = 0.02    # 2% risk per trade
    MAX_LEVERAGE = 10
    
    # AI Model Configuration
    MODEL_UPDATE_INTERVAL = 3600  # 1 hour in seconds
    PREDICTION_CONFIDENCE_THRESHOLD = 0.7
    LOOKBACK_PERIODS = 100
    FEATURE_ENGINEERING_WINDOW = 50
    
    # Database Configuration
    DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///bitget_trader.db')
    REDIS_URL = os.getenv('REDIS_URL', 'redis://localhost:6379/0')
    
    # Telegram Bot Configuration
    TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN', '')
    TELEGRAM_CHAT_ID = os.getenv('TELEGRAM_CHAT_ID', '')
    
    # Risk Management
    STOP_LOSS_PERCENTAGE = 0.02  # 2%
    TAKE_PROFIT_PERCENTAGE = 0.04  # 4%
    MAX_DAILY_TRADES = 20
    MAX_CONCURRENT_POSITIONS = 3
    
    # Technical Analysis Settings
    RSI_PERIOD = 14
    MACD_FAST = 12
    MACD_SLOW = 26
    MACD_SIGNAL = 9
    BOLLINGER_PERIOD = 20
    BOLLINGER_STD = 2
    
    # ML Model Parameters
    ENSEMBLE_MODELS = ['xgboost', 'lightgbm', 'neural_network']
    TRAIN_TEST_SPLIT = 0.8
    CROSS_VALIDATION_FOLDS = 5
    
    @classmethod
    def get_trading_pairs(cls) -> list:
        return [
            'BTC/USDT:USDT',
            'ETH/USDT:USDT',
            'BNB/USDT:USDT',
            'SOL/USDT:USDT',
            'ADA/USDT:USDT',
            'DOT/USDT:USDT',
            'LINK/USDT:USDT',
            'MATIC/USDT:USDT',
            'AVAX/USDT:USDT',
            'UNI/USDT:USDT'
        ]
    
    @classmethod
    def get_timeframes(cls) -> list:
        return ['1m', '5m', '15m', '1h', '4h', '1d']