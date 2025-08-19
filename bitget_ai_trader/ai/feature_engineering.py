import pandas as pd
import numpy as np
import ta
from typing import Dict, List, Tuple
from sklearn.preprocessing import StandardScaler, RobustScaler
import logging

logger = logging.getLogger(__name__)

class FeatureEngineer:
    def __init__(self):
        self.scaler = RobustScaler()
        self.feature_columns = []
        
    def add_technical_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add comprehensive technical analysis indicators"""
        df = df.copy()
        
        # Price-based indicators
        df['sma_7'] = ta.trend.sma_indicator(df['close'], window=7)
        df['sma_14'] = ta.trend.sma_indicator(df['close'], window=14)
        df['sma_21'] = ta.trend.sma_indicator(df['close'], window=21)
        df['sma_50'] = ta.trend.sma_indicator(df['close'], window=50)
        df['ema_12'] = ta.trend.ema_indicator(df['close'], window=12)
        df['ema_26'] = ta.trend.ema_indicator(df['close'], window=26)
        
        # MACD
        df['macd'] = ta.trend.macd_diff(df['close'])
        df['macd_signal'] = ta.trend.macd_signal(df['close'])
        df['macd_histogram'] = ta.trend.macd(df['close'])
        
        # RSI
        df['rsi'] = ta.momentum.rsi(df['close'], window=14)
        df['rsi_oversold'] = (df['rsi'] < 30).astype(int)
        df['rsi_overbought'] = (df['rsi'] > 70).astype(int)
        
        # Bollinger Bands
        bb_indicator = ta.volatility.BollingerBands(df['close'])
        df['bb_upper'] = bb_indicator.bollinger_hband()
        df['bb_lower'] = bb_indicator.bollinger_lband()
        df['bb_middle'] = bb_indicator.bollinger_mavg()
        df['bb_width'] = (df['bb_upper'] - df['bb_lower']) / df['bb_middle']
        df['bb_position'] = (df['close'] - df['bb_lower']) / (df['bb_upper'] - df['bb_lower'])
        
        # Stochastic Oscillator
        df['stoch_k'] = ta.momentum.stoch(df['high'], df['low'], df['close'])
        df['stoch_d'] = ta.momentum.stoch_signal(df['high'], df['low'], df['close'])
        
        # Williams %R
        df['williams_r'] = ta.momentum.williams_r(df['high'], df['low'], df['close'])
        
        # Average True Range (ATR)
        df['atr'] = ta.volatility.average_true_range(df['high'], df['low'], df['close'])
        
        # Volume indicators
        df['volume_sma'] = ta.volume.volume_sma(df['close'], df['volume'])
        df['volume_ratio'] = df['volume'] / df['volume_sma']
        
        # On-Balance Volume
        df['obv'] = ta.volume.on_balance_volume(df['close'], df['volume'])
        
        # Commodity Channel Index
        df['cci'] = ta.trend.cci(df['high'], df['low'], df['close'])
        
        # Money Flow Index
        df['mfi'] = ta.volume.money_flow_index(df['high'], df['low'], df['close'], df['volume'])
        
        return df
    
    def add_price_patterns(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add price pattern features"""
        df = df.copy()
        
        # Price changes
        df['price_change_1'] = df['close'].pct_change(1)
        df['price_change_3'] = df['close'].pct_change(3)
        df['price_change_5'] = df['close'].pct_change(5)
        df['price_change_10'] = df['close'].pct_change(10)
        
        # High-Low ratios
        df['hl_ratio'] = (df['high'] - df['low']) / df['close']
        df['oc_ratio'] = (df['open'] - df['close']) / df['close']
        
        # Gap analysis
        df['gap_up'] = ((df['open'] - df['close'].shift(1)) / df['close'].shift(1) > 0.01).astype(int)
        df['gap_down'] = ((df['open'] - df['close'].shift(1)) / df['close'].shift(1) < -0.01).astype(int)
        
        # Volatility measures
        df['volatility_5'] = df['price_change_1'].rolling(5).std()
        df['volatility_10'] = df['price_change_1'].rolling(10).std()
        df['volatility_20'] = df['price_change_1'].rolling(20).std()
        
        # Support and resistance levels
        df['resistance_level'] = df['high'].rolling(20).max()
        df['support_level'] = df['low'].rolling(20).min()
        df['distance_to_resistance'] = (df['resistance_level'] - df['close']) / df['close']
        df['distance_to_support'] = (df['close'] - df['support_level']) / df['close']
        
        return df
    
    def add_market_microstructure(self, df: pd.DataFrame, orderbook_data: List[Dict] = None) -> pd.DataFrame:
        """Add market microstructure features"""
        df = df.copy()
        
        # Volume-price analysis
        df['vwap'] = (df['volume'] * (df['high'] + df['low'] + df['close']) / 3).cumsum() / df['volume'].cumsum()
        df['price_vs_vwap'] = (df['close'] - df['vwap']) / df['vwap']
        
        # Volume patterns
        df['volume_ma_ratio'] = df['volume'] / df['volume'].rolling(20).mean()
        df['volume_spike'] = (df['volume'] > df['volume'].rolling(20).mean() * 2).astype(int)
        
        # Price momentum
        df['momentum_3'] = df['close'] / df['close'].shift(3) - 1
        df['momentum_5'] = df['close'] / df['close'].shift(5) - 1
        df['momentum_10'] = df['close'] / df['close'].shift(10) - 1
        
        # Acceleration
        df['acceleration'] = df['price_change_1'] - df['price_change_1'].shift(1)
        
        return df
    
    def add_time_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add time-based features"""
        df = df.copy()
        
        # Extract time components
        df['hour'] = df.index.hour
        df['day_of_week'] = df.index.dayofweek
        df['day_of_month'] = df.index.day
        df['month'] = df.index.month
        
        # Cyclical encoding for time features
        df['hour_sin'] = np.sin(2 * np.pi * df['hour'] / 24)
        df['hour_cos'] = np.cos(2 * np.pi * df['hour'] / 24)
        df['day_sin'] = np.sin(2 * np.pi * df['day_of_week'] / 7)
        df['day_cos'] = np.cos(2 * np.pi * df['day_of_week'] / 7)
        
        # Market session indicators
        df['asian_session'] = ((df['hour'] >= 0) & (df['hour'] < 8)).astype(int)
        df['european_session'] = ((df['hour'] >= 8) & (df['hour'] < 16)).astype(int)
        df['us_session'] = ((df['hour'] >= 16) & (df['hour'] < 24)).astype(int)
        
        return df
    
    def add_multi_timeframe_features(self, data_dict: Dict[str, pd.DataFrame]) -> pd.DataFrame:
        """Combine features from multiple timeframes"""
        base_df = data_dict.get('1m', pd.DataFrame())
        
        if base_df.empty:
            return base_df
        
        # Add higher timeframe trends
        for timeframe in ['5m', '15m', '1h', '4h']:
            if timeframe in data_dict:
                htf_df = data_dict[timeframe]
                
                # Resample to base timeframe
                htf_resampled = htf_df.resample('1T').ffill()
                
                # Add trend indicators from higher timeframes
                prefix = f"htf_{timeframe}_"
                base_df[f'{prefix}trend'] = htf_resampled['close'].pct_change(5)
                base_df[f'{prefix}rsi'] = ta.momentum.rsi(htf_resampled['close'])
                base_df[f'{prefix}volume_ratio'] = htf_resampled['volume'] / htf_resampled['volume'].rolling(10).mean()
        
        return base_df
    
    def create_target_variables(self, df: pd.DataFrame, prediction_horizons: List[int] = [1, 3, 5, 10]) -> pd.DataFrame:
        """Create target variables for different prediction horizons"""
        df = df.copy()
        
        for horizon in prediction_horizons:
            # Future price change
            df[f'target_return_{horizon}'] = df['close'].shift(-horizon) / df['close'] - 1
            
            # Binary classification targets
            df[f'target_up_{horizon}'] = (df[f'target_return_{horizon}'] > 0.001).astype(int)  # >0.1% up
            df[f'target_down_{horizon}'] = (df[f'target_return_{horizon}'] < -0.001).astype(int)  # >0.1% down
            
            # Multi-class targets
            conditions = [
                df[f'target_return_{horizon}'] > 0.002,   # Strong up
                df[f'target_return_{horizon}'] > 0.0005,  # Weak up
                df[f'target_return_{horizon}'] < -0.002,  # Strong down
                df[f'target_return_{horizon}'] < -0.0005  # Weak down
            ]
            choices = [2, 1, -2, -1]  # Strong up, weak up, strong down, weak down
            df[f'target_class_{horizon}'] = np.select(conditions, choices, default=0)  # Sideways
        
        return df
    
    def engineer_features(self, raw_data: Dict[str, pd.DataFrame], symbol: str) -> pd.DataFrame:
        """Main feature engineering pipeline"""
        try:
            logger.info(f"Starting feature engineering for {symbol}")
            
            # Start with base timeframe data
            df = raw_data.get('1m', pd.DataFrame())
            
            if df.empty:
                logger.warning(f"No data available for {symbol}")
                return df
            
            # Add all feature types
            df = self.add_technical_indicators(df)
            df = self.add_price_patterns(df)
            df = self.add_market_microstructure(df)
            df = self.add_time_features(df)
            
            # Add multi-timeframe features if available
            if len(raw_data) > 1:
                df = self.add_multi_timeframe_features(raw_data)
            
            # Create target variables
            df = self.create_target_variables(df)
            
            # Remove rows with NaN values
            initial_rows = len(df)
            df = df.dropna()
            final_rows = len(df)
            
            logger.info(f"Feature engineering completed for {symbol}: {initial_rows} -> {final_rows} rows")
            
            # Store feature column names for later use
            self.feature_columns = [col for col in df.columns if not col.startswith('target_')]
            
            return df
            
        except Exception as e:
            logger.error(f"Error in feature engineering for {symbol}: {e}")
            return pd.DataFrame()
    
    def prepare_ml_data(self, df: pd.DataFrame, target_horizon: int = 5) -> Tuple[np.ndarray, np.ndarray, List[str]]:
        """Prepare data for machine learning models"""
        try:
            # Select features (exclude target variables and OHLCV)
            feature_cols = [col for col in df.columns 
                          if not col.startswith('target_') 
                          and col not in ['open', 'high', 'low', 'close', 'volume']]
            
            X = df[feature_cols].values
            y = df[f'target_return_{target_horizon}'].values
            
            # Remove samples with NaN targets
            valid_mask = ~np.isnan(y)
            X = X[valid_mask]
            y = y[valid_mask]
            
            # Scale features
            X_scaled = self.scaler.fit_transform(X)
            
            logger.info(f"Prepared ML data: {X_scaled.shape[0]} samples, {X_scaled.shape[1]} features")
            
            return X_scaled, y, feature_cols
            
        except Exception as e:
            logger.error(f"Error preparing ML data: {e}")
            return np.array([]), np.array([]), []
    
    def get_feature_importance_analysis(self, df: pd.DataFrame) -> Dict[str, float]:
        """Analyze feature importance using correlation with targets"""
        try:
            feature_importance = {}
            
            feature_cols = [col for col in df.columns 
                          if not col.startswith('target_') 
                          and col not in ['open', 'high', 'low', 'close', 'volume']]
            
            # Calculate correlation with 5-period return target
            target_col = 'target_return_5'
            if target_col in df.columns:
                correlations = df[feature_cols].corrwith(df[target_col]).abs()
                feature_importance = correlations.sort_values(ascending=False).to_dict()
            
            return feature_importance
            
        except Exception as e:
            logger.error(f"Error in feature importance analysis: {e}")
            return {}