import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import logging
from typing import Dict, List, Any, Optional
import json

logger = logging.getLogger(__name__)

def format_currency(amount: float, currency: str = "USD") -> str:
    """Format currency with proper symbols"""
    if currency == "USD":
        return f"${amount:,.2f}"
    else:
        return f"{amount:,.2f} {currency}"

def format_percentage(value: float, decimals: int = 2) -> str:
    """Format percentage with proper sign"""
    sign = "+" if value > 0 else ""
    return f"{sign}{value:.{decimals}f}%"

def calculate_sharpe_ratio(returns: pd.Series, risk_free_rate: float = 0.02) -> float:
    """Calculate Sharpe ratio"""
    try:
        excess_returns = returns - (risk_free_rate / 365)  # Daily risk-free rate
        return excess_returns.mean() / excess_returns.std() * np.sqrt(365)
    except:
        return 0.0

def calculate_max_drawdown(equity_curve: pd.Series) -> Dict[str, float]:
    """Calculate maximum drawdown"""
    try:
        running_max = equity_curve.expanding().max()
        drawdown = (equity_curve - running_max) / running_max
        
        max_dd = drawdown.min()
        max_dd_start = drawdown.idxmin()
        
        # Find recovery point
        recovery_point = None
        for date in equity_curve.index[equity_curve.index > max_dd_start]:
            if equity_curve[date] >= running_max[max_dd_start]:
                recovery_point = date
                break
        
        return {
            'max_drawdown': max_dd,
            'max_drawdown_percentage': max_dd * 100,
            'drawdown_start': max_dd_start,
            'recovery_point': recovery_point,
            'drawdown_duration': (recovery_point - max_dd_start).days if recovery_point else None
        }
    except:
        return {'max_drawdown': 0, 'max_drawdown_percentage': 0}

def validate_trading_symbol(symbol: str) -> bool:
    """Validate if trading symbol is properly formatted"""
    try:
        # BitGet futures symbols should be in format: BASE/QUOTE:SETTLE
        if ':' not in symbol or '/' not in symbol:
            return False
        
        base_quote, settle = symbol.split(':')
        base, quote = base_quote.split('/')
        
        return len(base) >= 2 and len(quote) >= 3 and len(settle) >= 3
    except:
        return False

def calculate_position_value(size: float, price: float, leverage: int = 1) -> float:
    """Calculate position value including leverage"""
    return abs(size) * price * leverage

def calculate_liquidation_price(entry_price: float, leverage: int, side: str, 
                               maintenance_margin: float = 0.005) -> float:
    """Calculate liquidation price for futures position"""
    try:
        if side.lower() == 'long':
            # Long liquidation price
            return entry_price * (1 - (1/leverage) + maintenance_margin)
        else:
            # Short liquidation price
            return entry_price * (1 + (1/leverage) - maintenance_margin)
    except:
        return entry_price

def time_to_next_funding(current_time: datetime = None) -> timedelta:
    """Calculate time until next funding payment"""
    if current_time is None:
        current_time = datetime.utcnow()
    
    # BitGet funding times: 00:00, 08:00, 16:00 UTC
    funding_hours = [0, 8, 16]
    
    current_hour = current_time.hour
    
    # Find next funding hour
    next_funding_hour = None
    for hour in funding_hours:
        if hour > current_hour:
            next_funding_hour = hour
            break
    
    if next_funding_hour is None:
        # Next funding is tomorrow at 00:00
        next_funding_time = current_time.replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=1)
    else:
        next_funding_time = current_time.replace(hour=next_funding_hour, minute=0, second=0, microsecond=0)
    
    return next_funding_time - current_time

def calculate_funding_cost(position_size: float, mark_price: float, funding_rate: float) -> float:
    """Calculate funding cost for position"""
    return position_size * mark_price * funding_rate

def get_market_hours_info() -> Dict[str, Any]:
    """Get information about major market trading hours"""
    current_utc = datetime.utcnow()
    
    # Define major market hours (UTC)
    markets = {
        'Asian': {'open': 0, 'close': 8},
        'European': {'open': 8, 'close': 16},
        'US': {'open': 16, 'close': 24}
    }
    
    current_hour = current_utc.hour
    active_markets = []
    
    for market, hours in markets.items():
        if hours['open'] <= current_hour < hours['close']:
            active_markets.append(market)
    
    return {
        'current_utc_time': current_utc,
        'current_hour': current_hour,
        'active_markets': active_markets,
        'is_major_session': len(active_markets) > 0
    }

def calculate_correlation_matrix(price_data: Dict[str, pd.Series]) -> pd.DataFrame:
    """Calculate correlation matrix between different assets"""
    try:
        # Convert to DataFrame
        df = pd.DataFrame(price_data)
        
        # Calculate returns
        returns_df = df.pct_change().dropna()
        
        # Calculate correlation matrix
        correlation_matrix = returns_df.corr()
        
        return correlation_matrix
    except:
        return pd.DataFrame()

def detect_anomalies(data: pd.Series, method: str = 'iqr', threshold: float = 3.0) -> pd.Series:
    """Detect anomalies in time series data"""
    try:
        if method == 'iqr':
            Q1 = data.quantile(0.25)
            Q3 = data.quantile(0.75)
            IQR = Q3 - Q1
            lower_bound = Q1 - 1.5 * IQR
            upper_bound = Q3 + 1.5 * IQR
            
            anomalies = (data < lower_bound) | (data > upper_bound)
            
        elif method == 'zscore':
            z_scores = np.abs((data - data.mean()) / data.std())
            anomalies = z_scores > threshold
            
        else:
            anomalies = pd.Series(False, index=data.index)
        
        return anomalies
    except:
        return pd.Series(False, index=data.index)

def calculate_kelly_criterion(win_rate: float, avg_win: float, avg_loss: float) -> float:
    """Calculate Kelly Criterion for optimal position sizing"""
    try:
        if avg_loss == 0:
            return 0
        
        win_loss_ratio = avg_win / abs(avg_loss)
        kelly_percentage = win_rate - ((1 - win_rate) / win_loss_ratio)
        
        # Cap Kelly percentage for safety
        return max(0, min(0.25, kelly_percentage))  # Max 25%
    except:
        return 0

def generate_trade_id() -> str:
    """Generate unique trade ID"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    random_suffix = np.random.randint(1000, 9999)
    return f"TRADE_{timestamp}_{random_suffix}"

def save_json_data(data: Dict[str, Any], filepath: str) -> bool:
    """Save data to JSON file safely"""
    try:
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2, default=str)
        return True
    except Exception as e:
        logger.error(f"Error saving JSON data: {e}")
        return False

def load_json_data(filepath: str) -> Optional[Dict[str, Any]]:
    """Load data from JSON file safely"""
    try:
        with open(filepath, 'r') as f:
            return json.load(f)
    except Exception as e:
        logger.error(f"Error loading JSON data: {e}")
        return None

def format_duration(seconds: float) -> str:
    """Format duration in human-readable format"""
    if seconds < 60:
        return f"{seconds:.0f}s"
    elif seconds < 3600:
        return f"{seconds/60:.1f}m"
    elif seconds < 86400:
        return f"{seconds/3600:.1f}h"
    else:
        return f"{seconds/86400:.1f}d"

def calculate_volatility(prices: pd.Series, window: int = 20) -> float:
    """Calculate rolling volatility"""
    try:
        returns = prices.pct_change().dropna()
        volatility = returns.rolling(window).std().iloc[-1]
        return volatility * np.sqrt(365)  # Annualized
    except:
        return 0.0

def is_market_open() -> bool:
    """Check if crypto markets are considered 'open' (always true for crypto)"""
    # Crypto markets are 24/7, but we might want to avoid certain hours
    current_hour = datetime.utcnow().hour
    
    # Avoid very low liquidity hours (2-6 AM UTC)
    return not (2 <= current_hour <= 6)

def calculate_slippage_impact(order_size: float, average_volume: float) -> float:
    """Estimate slippage impact based on order size vs average volume"""
    try:
        volume_ratio = order_size / average_volume
        
        if volume_ratio < 0.01:
            return 0.0001  # 0.01% minimal slippage
        elif volume_ratio < 0.05:
            return 0.0005  # 0.05% low slippage
        elif volume_ratio < 0.1:
            return 0.001   # 0.1% medium slippage
        else:
            return 0.002   # 0.2% high slippage
    except:
        return 0.001  # Default slippage

class PerformanceTracker:
    """Track and analyze trading performance"""
    
    def __init__(self):
        self.trades = []
        self.daily_stats = {}
    
    def add_trade(self, trade_data: Dict[str, Any]):
        """Add trade to performance tracking"""
        self.trades.append(trade_data)
    
    def get_performance_summary(self) -> Dict[str, Any]:
        """Get comprehensive performance summary"""
        if not self.trades:
            return {}
        
        trades_df = pd.DataFrame(self.trades)
        
        total_trades = len(trades_df)
        winning_trades = len(trades_df[trades_df['pnl'] > 0])
        
        return {
            'total_trades': total_trades,
            'win_rate': winning_trades / total_trades,
            'total_pnl': trades_df['pnl'].sum(),
            'avg_pnl': trades_df['pnl'].mean(),
            'best_trade': trades_df['pnl'].max(),
            'worst_trade': trades_df['pnl'].min(),
            'profit_factor': self._calculate_profit_factor(trades_df)
        }
    
    def _calculate_profit_factor(self, trades_df: pd.DataFrame) -> float:
        """Calculate profit factor"""
        try:
            total_wins = trades_df[trades_df['pnl'] > 0]['pnl'].sum()
            total_losses = abs(trades_df[trades_df['pnl'] < 0]['pnl'].sum())
            
            return total_wins / total_losses if total_losses > 0 else float('inf')
        except:
            return 0.0