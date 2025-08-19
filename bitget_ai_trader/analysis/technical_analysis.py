import pandas as pd
import numpy as np
import ta
from typing import Dict, List, Tuple, Any
import logging

logger = logging.getLogger(__name__)

class AdvancedTechnicalAnalysis:
    def __init__(self):
        self.indicators = {}
        
    def calculate_momentum_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """Calculate advanced momentum indicators"""
        df = df.copy()
        
        # RSI variants
        df['rsi_14'] = ta.momentum.rsi(df['close'], window=14)
        df['rsi_21'] = ta.momentum.rsi(df['close'], window=21)
        df['rsi_divergence'] = self._calculate_rsi_divergence(df)
        
        # Stochastic indicators
        df['stoch_k'] = ta.momentum.stoch(df['high'], df['low'], df['close'])
        df['stoch_d'] = ta.momentum.stoch_signal(df['high'], df['low'], df['close'])
        df['stoch_rsi'] = ta.momentum.stochrsi(df['close'])
        
        # Williams %R
        df['williams_r'] = ta.momentum.williams_r(df['high'], df['low'], df['close'])
        
        # Rate of Change (ROC)
        df['roc_10'] = ta.momentum.roc(df['close'], window=10)
        df['roc_20'] = ta.momentum.roc(df['close'], window=20)
        
        # Awesome Oscillator
        df['ao'] = ta.momentum.awesome_oscillator(df['high'], df['low'])
        
        # MACD variations
        df['macd'] = ta.trend.macd_diff(df['close'])
        df['macd_signal'] = ta.trend.macd_signal(df['close'])
        df['macd_histogram'] = ta.trend.macd(df['close'])
        
        return df
    
    def calculate_trend_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """Calculate trend-following indicators"""
        df = df.copy()
        
        # Moving averages
        for period in [7, 14, 21, 50, 100, 200]:
            df[f'sma_{period}'] = ta.trend.sma_indicator(df['close'], window=period)
            df[f'ema_{period}'] = ta.trend.ema_indicator(df['close'], window=period)
        
        # Moving average crossovers
        df['ma_cross_bullish'] = (df['sma_14'] > df['sma_50']) & (df['sma_14'].shift(1) <= df['sma_50'].shift(1))
        df['ma_cross_bearish'] = (df['sma_14'] < df['sma_50']) & (df['sma_14'].shift(1) >= df['sma_50'].shift(1))
        
        # Parabolic SAR
        df['psar'] = ta.trend.psar_down(df['high'], df['low'], df['close'])
        df['psar_signal'] = (df['close'] > df['psar']).astype(int)
        
        # Average Directional Index (ADX)
        df['adx'] = ta.trend.adx(df['high'], df['low'], df['close'])
        df['adx_pos'] = ta.trend.adx_pos(df['high'], df['low'], df['close'])
        df['adx_neg'] = ta.trend.adx_neg(df['high'], df['low'], df['close'])
        
        # Aroon indicators
        df['aroon_up'] = ta.trend.aroon_up(df['high'], df['low'])
        df['aroon_down'] = ta.trend.aroon_down(df['high'], df['low'])
        df['aroon_indicator'] = df['aroon_up'] - df['aroon_down']
        
        # Commodity Channel Index
        df['cci'] = ta.trend.cci(df['high'], df['low'], df['close'])
        
        return df
    
    def calculate_volatility_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """Calculate volatility indicators"""
        df = df.copy()
        
        # Bollinger Bands
        bb_indicator = ta.volatility.BollingerBands(df['close'])
        df['bb_upper'] = bb_indicator.bollinger_hband()
        df['bb_lower'] = bb_indicator.bollinger_lband()
        df['bb_middle'] = bb_indicator.bollinger_mavg()
        df['bb_width'] = (df['bb_upper'] - df['bb_lower']) / df['bb_middle']
        df['bb_position'] = (df['close'] - df['bb_lower']) / (df['bb_upper'] - df['bb_lower'])
        
        # Keltner Channels
        kc_indicator = ta.volatility.KeltnerChannel(df['high'], df['low'], df['close'])
        df['kc_upper'] = kc_indicator.keltner_channel_hband()
        df['kc_lower'] = kc_indicator.keltner_channel_lband()
        df['kc_middle'] = kc_indicator.keltner_channel_mband()
        
        # Average True Range
        df['atr'] = ta.volatility.average_true_range(df['high'], df['low'], df['close'])
        df['atr_percentage'] = df['atr'] / df['close'] * 100
        
        # Donchian Channels
        df['dc_upper'] = ta.volatility.donchian_channel_hband(df['high'], df['low'], df['close'])
        df['dc_lower'] = ta.volatility.donchian_channel_lband(df['high'], df['low'], df['close'])
        
        # Volatility measures
        df['volatility_5'] = df['close'].rolling(5).std()
        df['volatility_10'] = df['close'].rolling(10).std()
        df['volatility_20'] = df['close'].rolling(20).std()
        
        return df
    
    def calculate_volume_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """Calculate volume-based indicators"""
        df = df.copy()
        
        # On-Balance Volume
        df['obv'] = ta.volume.on_balance_volume(df['close'], df['volume'])
        
        # Volume-Price Trend
        df['vpt'] = ta.volume.volume_price_trend(df['close'], df['volume'])
        
        # Money Flow Index
        df['mfi'] = ta.volume.money_flow_index(df['high'], df['low'], df['close'], df['volume'])
        
        # Accumulation/Distribution Line
        df['ad_line'] = ta.volume.acc_dist_index(df['high'], df['low'], df['close'], df['volume'])
        
        # Chaikin Money Flow
        df['cmf'] = ta.volume.chaikin_money_flow(df['high'], df['low'], df['close'], df['volume'])
        
        # Volume Moving Averages
        df['volume_sma_10'] = df['volume'].rolling(10).mean()
        df['volume_sma_20'] = df['volume'].rolling(20).mean()
        df['volume_ratio'] = df['volume'] / df['volume_sma_20']
        
        # Volume spike detection
        df['volume_spike'] = (df['volume'] > df['volume_sma_20'] * 2).astype(int)
        
        return df
    
    def calculate_support_resistance(self, df: pd.DataFrame, window: int = 20) -> pd.DataFrame:
        """Calculate dynamic support and resistance levels"""
        df = df.copy()
        
        # Rolling support and resistance
        df['resistance'] = df['high'].rolling(window).max()
        df['support'] = df['low'].rolling(window).min()
        
        # Distance to support/resistance
        df['distance_to_resistance'] = (df['resistance'] - df['close']) / df['close']
        df['distance_to_support'] = (df['close'] - df['support']) / df['close']
        
        # Pivot points
        df['pivot'] = (df['high'] + df['low'] + df['close']) / 3
        df['r1'] = 2 * df['pivot'] - df['low']
        df['s1'] = 2 * df['pivot'] - df['high']
        df['r2'] = df['pivot'] + (df['high'] - df['low'])
        df['s2'] = df['pivot'] - (df['high'] - df['low'])
        
        return df
    
    def detect_chart_patterns(self, df: pd.DataFrame) -> pd.DataFrame:
        """Detect common chart patterns"""
        df = df.copy()
        
        # Doji patterns
        df['doji'] = (abs(df['open'] - df['close']) / (df['high'] - df['low']) < 0.1).astype(int)
        
        # Hammer patterns
        lower_shadow = df['close'] - df['low']
        upper_shadow = df['high'] - df['close']
        body = abs(df['close'] - df['open'])
        
        df['hammer'] = ((lower_shadow > 2 * body) & (upper_shadow < body)).astype(int)
        df['shooting_star'] = ((upper_shadow > 2 * body) & (lower_shadow < body)).astype(int)
        
        # Engulfing patterns
        df['bullish_engulfing'] = (
            (df['close'] > df['open']) &  # Current candle is bullish
            (df['close'].shift(1) < df['open'].shift(1)) &  # Previous candle is bearish
            (df['open'] < df['close'].shift(1)) &  # Current open < previous close
            (df['close'] > df['open'].shift(1))  # Current close > previous open
        ).astype(int)
        
        df['bearish_engulfing'] = (
            (df['close'] < df['open']) &  # Current candle is bearish
            (df['close'].shift(1) > df['open'].shift(1)) &  # Previous candle is bullish
            (df['open'] > df['close'].shift(1)) &  # Current open > previous close
            (df['close'] < df['open'].shift(1))  # Current close < previous open
        ).astype(int)
        
        return df
    
    def _calculate_rsi_divergence(self, df: pd.DataFrame, window: int = 14) -> pd.Series:
        """Calculate RSI divergence"""
        rsi = ta.momentum.rsi(df['close'], window=window)
        
        # Find local peaks and troughs
        price_peaks = (df['close'] > df['close'].shift(1)) & (df['close'] > df['close'].shift(-1))
        price_troughs = (df['close'] < df['close'].shift(1)) & (df['close'] < df['close'].shift(-1))
        
        rsi_peaks = (rsi > rsi.shift(1)) & (rsi > rsi.shift(-1))
        rsi_troughs = (rsi < rsi.shift(1)) & (rsi < rsi.shift(-1))
        
        # Simplified divergence detection
        bullish_div = price_troughs & ~rsi_troughs
        bearish_div = price_peaks & ~rsi_peaks
        
        divergence = pd.Series(0, index=df.index)
        divergence[bullish_div] = 1
        divergence[bearish_div] = -1
        
        return divergence
    
    def calculate_all_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """Calculate all technical indicators"""
        try:
            logger.info("Calculating technical indicators...")
            
            df = self.calculate_momentum_indicators(df)
            df = self.calculate_trend_indicators(df)
            df = self.calculate_volatility_indicators(df)
            df = self.calculate_volume_indicators(df)
            df = self.calculate_support_resistance(df)
            df = self.detect_chart_patterns(df)
            
            logger.info(f"Technical analysis completed. Shape: {df.shape}")
            
            return df
            
        except Exception as e:
            logger.error(f"Error calculating technical indicators: {e}")
            return df
    
    def get_current_market_condition(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze current market condition"""
        if df.empty:
            return {}
        
        latest = df.iloc[-1]
        
        # Trend analysis
        trend_score = 0
        if latest['sma_14'] > latest['sma_50']:
            trend_score += 1
        if latest['ema_12'] > latest['ema_26']:
            trend_score += 1
        if latest['close'] > latest['sma_21']:
            trend_score += 1
        if latest['adx'] > 25:
            trend_score += 1
        
        trend_strength = 'STRONG' if trend_score >= 3 else 'MEDIUM' if trend_score >= 2 else 'WEAK'
        trend_direction = 'BULLISH' if latest['close'] > latest['sma_21'] else 'BEARISH'
        
        # Momentum analysis
        momentum_score = 0
        if latest['rsi_14'] > 50:
            momentum_score += 1
        if latest['macd'] > latest['macd_signal']:
            momentum_score += 1
        if latest['stoch_k'] > latest['stoch_d']:
            momentum_score += 1
        if latest['ao'] > 0:
            momentum_score += 1
        
        momentum_strength = 'STRONG' if momentum_score >= 3 else 'MEDIUM' if momentum_score >= 2 else 'WEAK'
        
        # Volatility analysis
        volatility_level = 'HIGH' if latest['atr_percentage'] > 2 else 'MEDIUM' if latest['atr_percentage'] > 1 else 'LOW'
        
        # Volume analysis
        volume_condition = 'HIGH' if latest['volume_ratio'] > 1.5 else 'NORMAL' if latest['volume_ratio'] > 0.8 else 'LOW'
        
        return {
            'trend_direction': trend_direction,
            'trend_strength': trend_strength,
            'momentum_strength': momentum_strength,
            'volatility_level': volatility_level,
            'volume_condition': volume_condition,
            'rsi': latest['rsi_14'],
            'macd_signal': 'BULLISH' if latest['macd'] > latest['macd_signal'] else 'BEARISH',
            'bb_position': latest['bb_position'],
            'support_level': latest['support'],
            'resistance_level': latest['resistance']
        }

class PatternRecognition:
    def __init__(self):
        self.patterns = {}
    
    def detect_head_and_shoulders(self, df: pd.DataFrame, window: int = 20) -> pd.Series:
        """Detect head and shoulders pattern"""
        highs = df['high'].rolling(window).max()
        pattern = pd.Series(0, index=df.index)
        
        for i in range(window*2, len(df)-window):
            # Simplified head and shoulders detection
            left_shoulder = highs.iloc[i-window]
            head = highs.iloc[i]
            right_shoulder = highs.iloc[i+window]
            
            if (head > left_shoulder * 1.02 and 
                head > right_shoulder * 1.02 and
                abs(left_shoulder - right_shoulder) / left_shoulder < 0.05):
                pattern.iloc[i] = -1  # Bearish pattern
        
        return pattern
    
    def detect_double_top_bottom(self, df: pd.DataFrame, window: int = 15) -> pd.Series:
        """Detect double top and double bottom patterns"""
        pattern = pd.Series(0, index=df.index)
        
        # Find local peaks and troughs
        peaks = (df['high'] > df['high'].shift(1)) & (df['high'] > df['high'].shift(-1))
        troughs = (df['low'] < df['low'].shift(1)) & (df['low'] < df['low'].shift(-1))
        
        peak_prices = df.loc[peaks, 'high']
        trough_prices = df.loc[troughs, 'low']
        
        # Detect double tops
        for i in range(1, len(peak_prices)):
            current_peak = peak_prices.iloc[i]
            prev_peak = peak_prices.iloc[i-1]
            
            if abs(current_peak - prev_peak) / prev_peak < 0.02:  # Within 2%
                pattern.loc[peak_prices.index[i]] = -1  # Bearish
        
        # Detect double bottoms
        for i in range(1, len(trough_prices)):
            current_trough = trough_prices.iloc[i]
            prev_trough = trough_prices.iloc[i-1]
            
            if abs(current_trough - prev_trough) / prev_trough < 0.02:  # Within 2%
                pattern.loc[trough_prices.index[i]] = 1  # Bullish
        
        return pattern
    
    def detect_triangles(self, df: pd.DataFrame, window: int = 20) -> pd.Series:
        """Detect triangle patterns (ascending, descending, symmetrical)"""
        pattern = pd.Series(0, index=df.index)
        
        for i in range(window, len(df)-window):
            # Get recent highs and lows
            recent_highs = df['high'].iloc[i-window:i+1]
            recent_lows = df['low'].iloc[i-window:i+1]
            
            # Calculate trend lines
            high_trend = np.polyfit(range(len(recent_highs)), recent_highs, 1)[0]
            low_trend = np.polyfit(range(len(recent_lows)), recent_lows, 1)[0]
            
            # Classify triangle type
            if high_trend < -0.0001 and abs(low_trend) < 0.0001:  # Descending triangle
                pattern.iloc[i] = -0.5
            elif abs(high_trend) < 0.0001 and low_trend > 0.0001:  # Ascending triangle
                pattern.iloc[i] = 0.5
            elif high_trend < -0.0001 and low_trend > 0.0001:  # Symmetrical triangle
                pattern.iloc[i] = 0.3
        
        return pattern
    
    def detect_flag_patterns(self, df: pd.DataFrame, window: int = 10) -> pd.Series:
        """Detect flag and pennant patterns"""
        pattern = pd.Series(0, index=df.index)
        
        # Calculate price momentum
        momentum = df['close'].pct_change(window)
        
        for i in range(window*2, len(df)):
            # Strong move followed by consolidation
            strong_move = abs(momentum.iloc[i-window]) > 0.05  # 5% move
            
            if strong_move:
                # Check for consolidation (low volatility)
                recent_volatility = df['close'].iloc[i-window:i].std()
                avg_volatility = df['close'].rolling(window*3).std().iloc[i]
                
                if recent_volatility < avg_volatility * 0.5:
                    # Determine flag direction
                    if momentum.iloc[i-window] > 0:
                        pattern.iloc[i] = 1  # Bullish flag
                    else:
                        pattern.iloc[i] = -1  # Bearish flag
        
        return pattern
    
    def analyze_all_patterns(self, df: pd.DataFrame) -> pd.DataFrame:
        """Detect all chart patterns"""
        df = df.copy()
        
        df['head_shoulders'] = self.detect_head_and_shoulders(df)
        df['double_pattern'] = self.detect_double_top_bottom(df)
        df['triangle_pattern'] = self.detect_triangles(df)
        df['flag_pattern'] = self.detect_flag_patterns(df)
        
        # Combined pattern score
        df['pattern_score'] = (
            df['head_shoulders'] * 0.3 +
            df['double_pattern'] * 0.3 +
            df['triangle_pattern'] * 0.2 +
            df['flag_pattern'] * 0.2
        )
        
        return df

class MarketRegimeDetection:
    def __init__(self):
        self.regimes = ['TRENDING_UP', 'TRENDING_DOWN', 'RANGING', 'HIGH_VOLATILITY']
    
    def detect_market_regime(self, df: pd.DataFrame) -> str:
        """Detect current market regime"""
        if df.empty:
            return 'UNKNOWN'
        
        latest = df.iloc[-1]
        recent_data = df.tail(50)
        
        # Calculate regime indicators
        trend_strength = latest.get('adx', 0)
        volatility = recent_data['close'].std() / recent_data['close'].mean()
        price_trend = (latest['close'] - df['close'].iloc[-21]) / df['close'].iloc[-21]
        
        # Determine regime
        if trend_strength > 25:
            if price_trend > 0.02:
                return 'TRENDING_UP'
            elif price_trend < -0.02:
                return 'TRENDING_DOWN'
        
        if volatility > 0.05:
            return 'HIGH_VOLATILITY'
        
        return 'RANGING'
    
    def get_regime_strategy(self, regime: str) -> Dict[str, Any]:
        """Get trading strategy based on market regime"""
        strategies = {
            'TRENDING_UP': {
                'strategy': 'trend_following',
                'entry_signals': ['ma_cross_bullish', 'rsi_oversold'],
                'risk_multiplier': 1.0,
                'take_profit_multiplier': 1.5
            },
            'TRENDING_DOWN': {
                'strategy': 'trend_following',
                'entry_signals': ['ma_cross_bearish', 'rsi_overbought'],
                'risk_multiplier': 1.0,
                'take_profit_multiplier': 1.5
            },
            'RANGING': {
                'strategy': 'mean_reversion',
                'entry_signals': ['bb_position', 'rsi_extreme'],
                'risk_multiplier': 0.7,
                'take_profit_multiplier': 1.0
            },
            'HIGH_VOLATILITY': {
                'strategy': 'breakout',
                'entry_signals': ['volume_spike', 'volatility_breakout'],
                'risk_multiplier': 1.5,
                'take_profit_multiplier': 2.0
            }
        }
        
        return strategies.get(regime, strategies['RANGING'])