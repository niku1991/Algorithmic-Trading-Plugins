import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Tuple
import logging
from datetime import datetime, timedelta
from config.settings import Config

logger = logging.getLogger(__name__)

class AdvancedRiskManager:
    def __init__(self):
        self.max_risk_per_trade = Config.RISK_PER_TRADE
        self.max_position_size = Config.MAX_POSITION_SIZE
        self.max_leverage = Config.MAX_LEVERAGE
        self.max_daily_trades = Config.MAX_DAILY_TRADES
        self.max_concurrent_positions = Config.MAX_CONCURRENT_POSITIONS
        
        # Risk tracking
        self.daily_trades = 0
        self.daily_pnl = 0
        self.current_positions = []
        self.trade_history = []
        self.last_reset_date = datetime.now().date()
        
    def calculate_position_size(self, account_balance: float, entry_price: float, 
                              stop_loss_price: float, confidence: float = 1.0) -> Dict[str, float]:
        """Calculate optimal position size using Kelly Criterion and risk management"""
        try:
            # Reset daily counters if new day
            self._reset_daily_counters()
            
            # Base risk amount
            risk_amount = account_balance * self.max_risk_per_trade
            
            # Adjust risk based on confidence
            confidence_multiplier = min(confidence * 1.5, 1.0)  # Max 1.0x multiplier
            adjusted_risk = risk_amount * confidence_multiplier
            
            # Calculate risk per unit
            risk_per_unit = abs(entry_price - stop_loss_price)
            
            if risk_per_unit == 0:
                return {'size': 0, 'leverage': 1, 'risk_amount': 0}
            
            # Position size based on risk
            position_size = adjusted_risk / risk_per_unit
            
            # Apply maximum position size limit
            max_size_by_balance = account_balance * self.max_position_size
            position_size = min(position_size, max_size_by_balance / entry_price)
            
            # Calculate required leverage
            position_value = position_size * entry_price
            required_leverage = min(position_value / account_balance, self.max_leverage)
            
            # Additional safety checks
            if self.daily_trades >= self.max_daily_trades:
                logger.warning("Daily trade limit reached")
                return {'size': 0, 'leverage': 1, 'risk_amount': 0}
            
            if len(self.current_positions) >= self.max_concurrent_positions:
                logger.warning("Maximum concurrent positions reached")
                return {'size': 0, 'leverage': 1, 'risk_amount': 0}
            
            return {
                'size': position_size,
                'leverage': max(1, int(required_leverage)),
                'risk_amount': adjusted_risk,
                'position_value': position_value
            }
            
        except Exception as e:
            logger.error(f"Error calculating position size: {e}")
            return {'size': 0, 'leverage': 1, 'risk_amount': 0}
    
    def validate_trade(self, signal: Dict[str, Any], account_balance: float, 
                      current_positions: List[Dict]) -> Dict[str, Any]:
        """Validate if trade should be executed based on risk parameters"""
        try:
            self.current_positions = current_positions
            
            validation_result = {
                'approved': False,
                'reason': '',
                'position_size': 0,
                'leverage': 1,
                'stop_loss': signal.get('stop_loss', 0),
                'take_profit': signal.get('target_price', 0)
            }
            
            # Check if signal is strong enough
            if signal.get('confidence', 0) < 0.6:
                validation_result['reason'] = 'Low confidence signal'
                return validation_result
            
            if signal.get('strength', 'WEAK') == 'WEAK':
                validation_result['reason'] = 'Weak signal strength'
                return validation_result
            
            # Check daily limits
            if self.daily_trades >= self.max_daily_trades:
                validation_result['reason'] = 'Daily trade limit exceeded'
                return validation_result
            
            # Check concurrent positions
            if len(current_positions) >= self.max_concurrent_positions:
                validation_result['reason'] = 'Maximum concurrent positions reached'
                return validation_result
            
            # Check account balance
            if account_balance < 100:  # Minimum $100
                validation_result['reason'] = 'Insufficient account balance'
                return validation_result
            
            # Calculate position size
            position_calc = self.calculate_position_size(
                account_balance,
                signal['current_price'],
                signal['stop_loss'],
                signal['confidence']
            )
            
            if position_calc['size'] == 0:
                validation_result['reason'] = 'Position size calculation failed'
                return validation_result
            
            # Validate risk-reward ratio
            entry_price = signal['current_price']
            stop_loss = signal['stop_loss']
            take_profit = signal['target_price']
            
            risk = abs(entry_price - stop_loss) / entry_price
            reward = abs(take_profit - entry_price) / entry_price
            
            if reward / risk < 1.5:  # Minimum 1.5:1 risk-reward
                validation_result['reason'] = 'Poor risk-reward ratio'
                return validation_result
            
            # Check market conditions
            if self._check_adverse_market_conditions():
                validation_result['reason'] = 'Adverse market conditions detected'
                return validation_result
            
            # All checks passed
            validation_result.update({
                'approved': True,
                'reason': 'Trade approved',
                'position_size': position_calc['size'],
                'leverage': position_calc['leverage'],
                'risk_amount': position_calc['risk_amount'],
                'risk_reward_ratio': reward / risk
            })
            
            return validation_result
            
        except Exception as e:
            logger.error(f"Error validating trade: {e}")
            return {'approved': False, 'reason': f'Validation error: {e}'}
    
    def calculate_portfolio_risk(self, positions: List[Dict], account_balance: float) -> Dict[str, float]:
        """Calculate overall portfolio risk metrics"""
        try:
            if not positions:
                return {
                    'total_exposure': 0,
                    'total_risk': 0,
                    'risk_percentage': 0,
                    'leverage_ratio': 1,
                    'correlation_risk': 0
                }
            
            total_exposure = sum(abs(pos['size'] * pos['markPrice']) for pos in positions)
            total_risk = sum(abs(pos['unrealizedPnl']) for pos in positions if pos['unrealizedPnl'] < 0)
            
            # Calculate correlation risk (simplified)
            symbols = [pos['symbol'] for pos in positions]
            correlation_risk = len(set(symbols)) / len(symbols)  # Diversification ratio
            
            return {
                'total_exposure': total_exposure,
                'total_risk': total_risk,
                'risk_percentage': total_risk / account_balance * 100,
                'leverage_ratio': total_exposure / account_balance,
                'correlation_risk': 1 - correlation_risk,  # Higher = more correlated
                'position_count': len(positions)
            }
            
        except Exception as e:
            logger.error(f"Error calculating portfolio risk: {e}")
            return {}
    
    def should_close_position(self, position: Dict, current_price: float, 
                            market_condition: Dict) -> Dict[str, Any]:
        """Determine if position should be closed based on risk management"""
        try:
            decision = {
                'should_close': False,
                'reason': '',
                'urgency': 'LOW'
            }
            
            entry_price = position.get('entryPrice', current_price)
            side = position.get('side', 'long')
            unrealized_pnl = position.get('unrealizedPnl', 0)
            
            # Calculate current return
            if side == 'long':
                current_return = (current_price - entry_price) / entry_price
            else:
                current_return = (entry_price - current_price) / entry_price
            
            # Stop loss check
            if current_return < -self.max_risk_per_trade:
                decision.update({
                    'should_close': True,
                    'reason': 'Stop loss triggered',
                    'urgency': 'HIGH'
                })
                return decision
            
            # Take profit check (dynamic based on volatility)
            volatility = market_condition.get('volatility_level', 'MEDIUM')
            take_profit_threshold = 0.04 if volatility == 'HIGH' else 0.03
            
            if current_return > take_profit_threshold:
                decision.update({
                    'should_close': True,
                    'reason': 'Take profit target reached',
                    'urgency': 'MEDIUM'
                })
                return decision
            
            # Trend reversal check
            if market_condition.get('trend_direction') != ('BULLISH' if side == 'long' else 'BEARISH'):
                if abs(current_return) > 0.01:  # Only if some profit/loss
                    decision.update({
                        'should_close': True,
                        'reason': 'Trend reversal detected',
                        'urgency': 'MEDIUM'
                    })
                    return decision
            
            # Time-based exit (holding period too long)
            # This would require position timestamp - simplified here
            
            return decision
            
        except Exception as e:
            logger.error(f"Error in position closure decision: {e}")
            return {'should_close': False, 'reason': 'Error in analysis'}
    
    def update_stop_loss(self, position: Dict, current_price: float, 
                        volatility: float) -> Optional[float]:
        """Update stop loss using trailing stop logic"""
        try:
            entry_price = position.get('entryPrice', current_price)
            side = position.get('side', 'long')
            current_stop = position.get('stopLoss', entry_price)
            
            # Calculate current return
            if side == 'long':
                current_return = (current_price - entry_price) / entry_price
                
                # Only move stop loss up for long positions
                if current_return > 0.02:  # 2% profit
                    # Trailing stop based on ATR/volatility
                    new_stop = current_price * (1 - volatility * 2)
                    
                    if new_stop > current_stop:
                        return new_stop
            else:  # short position
                current_return = (entry_price - current_price) / entry_price
                
                # Only move stop loss down for short positions
                if current_return > 0.02:  # 2% profit
                    new_stop = current_price * (1 + volatility * 2)
                    
                    if new_stop < current_stop:
                        return new_stop
            
            return None  # No update needed
            
        except Exception as e:
            logger.error(f"Error updating stop loss: {e}")
            return None
    
    def check_drawdown_limits(self, account_balance: float, peak_balance: float) -> Dict[str, Any]:
        """Check if drawdown limits are exceeded"""
        try:
            max_drawdown_limit = 0.15  # 15% maximum drawdown
            current_drawdown = (peak_balance - account_balance) / peak_balance
            
            result = {
                'current_drawdown': current_drawdown,
                'drawdown_percentage': current_drawdown * 100,
                'limit_exceeded': current_drawdown > max_drawdown_limit,
                'action_required': False
            }
            
            if current_drawdown > max_drawdown_limit:
                result.update({
                    'action_required': True,
                    'recommended_action': 'REDUCE_RISK',
                    'message': f'Drawdown limit exceeded: {current_drawdown*100:.2f}%'
                })
            elif current_drawdown > max_drawdown_limit * 0.8:  # 80% of limit
                result.update({
                    'action_required': True,
                    'recommended_action': 'CAUTION',
                    'message': 'Approaching drawdown limit'
                })
            
            return result
            
        except Exception as e:
            logger.error(f"Error checking drawdown limits: {e}")
            return {'limit_exceeded': False, 'action_required': False}
    
    def _reset_daily_counters(self):
        """Reset daily counters if new day"""
        current_date = datetime.now().date()
        if current_date > self.last_reset_date:
            self.daily_trades = 0
            self.daily_pnl = 0
            self.last_reset_date = current_date
    
    def _check_adverse_market_conditions(self) -> bool:
        """Check for adverse market conditions that should prevent trading"""
        # This could be enhanced with external data sources
        # For now, implement basic checks
        
        current_hour = datetime.now().hour
        
        # Avoid trading during low liquidity hours (example)
        if 2 <= current_hour <= 6:  # Early morning UTC
            return True
        
        # Could add checks for:
        # - Major news events
        # - Market holidays
        # - High correlation across positions
        # - Extreme VIX levels
        
        return False
    
    def record_trade(self, trade_result: Dict[str, Any]):
        """Record trade result for risk tracking"""
        try:
            self.daily_trades += 1
            
            pnl = trade_result.get('pnl', 0)
            self.daily_pnl += pnl
            
            trade_record = {
                'timestamp': datetime.now().isoformat(),
                'symbol': trade_result.get('symbol', ''),
                'side': trade_result.get('side', ''),
                'size': trade_result.get('size', 0),
                'entry_price': trade_result.get('entry_price', 0),
                'exit_price': trade_result.get('exit_price', 0),
                'pnl': pnl,
                'pnl_percentage': trade_result.get('pnl_percentage', 0),
                'duration': trade_result.get('duration', 0)
            }
            
            self.trade_history.append(trade_record)
            
            # Keep only last 1000 trades
            if len(self.trade_history) > 1000:
                self.trade_history = self.trade_history[-1000:]
            
        except Exception as e:
            logger.error(f"Error recording trade: {e}")
    
    def get_risk_metrics(self) -> Dict[str, Any]:
        """Calculate comprehensive risk metrics"""
        try:
            if not self.trade_history:
                return {}
            
            trades_df = pd.DataFrame(self.trade_history)
            
            # Calculate key metrics
            total_trades = len(trades_df)
            winning_trades = len(trades_df[trades_df['pnl'] > 0])
            losing_trades = len(trades_df[trades_df['pnl'] < 0])
            
            win_rate = winning_trades / total_trades if total_trades > 0 else 0
            
            avg_win = trades_df[trades_df['pnl'] > 0]['pnl'].mean() if winning_trades > 0 else 0
            avg_loss = abs(trades_df[trades_df['pnl'] < 0]['pnl'].mean()) if losing_trades > 0 else 0
            
            profit_factor = (avg_win * winning_trades) / (avg_loss * losing_trades) if losing_trades > 0 else float('inf')
            
            # Calculate Sharpe ratio (simplified)
            returns = trades_df['pnl_percentage']
            sharpe_ratio = returns.mean() / returns.std() if returns.std() > 0 else 0
            
            # Maximum drawdown
            cumulative_returns = (1 + returns / 100).cumprod()
            rolling_max = cumulative_returns.expanding().max()
            drawdown = (cumulative_returns - rolling_max) / rolling_max
            max_drawdown = drawdown.min()
            
            return {
                'total_trades': total_trades,
                'win_rate': win_rate,
                'profit_factor': profit_factor,
                'avg_win': avg_win,
                'avg_loss': avg_loss,
                'sharpe_ratio': sharpe_ratio,
                'max_drawdown': max_drawdown,
                'daily_trades_today': self.daily_trades,
                'daily_pnl_today': self.daily_pnl,
                'current_positions': len(self.current_positions)
            }
            
        except Exception as e:
            logger.error(f"Error calculating risk metrics: {e}")
            return {}
    
    def emergency_stop_check(self, account_balance: float, initial_balance: float) -> Dict[str, Any]:
        """Check if emergency stop conditions are met"""
        try:
            total_loss_percentage = (initial_balance - account_balance) / initial_balance
            
            emergency_conditions = []
            
            # Major loss threshold
            if total_loss_percentage > 0.20:  # 20% total loss
                emergency_conditions.append('Major account loss detected')
            
            # Daily loss threshold
            daily_loss_percentage = abs(self.daily_pnl) / account_balance
            if self.daily_pnl < 0 and daily_loss_percentage > 0.05:  # 5% daily loss
                emergency_conditions.append('Daily loss limit exceeded')
            
            # Consecutive losing trades
            if len(self.trade_history) >= 5:
                recent_trades = self.trade_history[-5:]
                if all(trade['pnl'] < 0 for trade in recent_trades):
                    emergency_conditions.append('Five consecutive losing trades')
            
            return {
                'emergency_stop': len(emergency_conditions) > 0,
                'conditions': emergency_conditions,
                'total_loss_percentage': total_loss_percentage,
                'daily_loss_percentage': daily_loss_percentage if self.daily_pnl < 0 else 0
            }
            
        except Exception as e:
            logger.error(f"Error in emergency stop check: {e}")
            return {'emergency_stop': False, 'conditions': []}

class DynamicRiskAdjustment:
    def __init__(self):
        self.volatility_window = 20
        self.performance_window = 50
        
    def adjust_risk_based_on_performance(self, trade_history: List[Dict], 
                                       base_risk: float) -> float:
        """Dynamically adjust risk based on recent performance"""
        try:
            if len(trade_history) < 10:
                return base_risk
            
            recent_trades = trade_history[-self.performance_window:]
            recent_df = pd.DataFrame(recent_trades)
            
            # Calculate recent performance metrics
            win_rate = len(recent_df[recent_df['pnl'] > 0]) / len(recent_df)
            avg_return = recent_df['pnl_percentage'].mean()
            volatility = recent_df['pnl_percentage'].std()
            
            # Adjust risk based on performance
            performance_multiplier = 1.0
            
            # Increase risk if performing well
            if win_rate > 0.6 and avg_return > 0:
                performance_multiplier = min(1.5, 1 + (win_rate - 0.5))
            
            # Decrease risk if performing poorly
            elif win_rate < 0.4 or avg_return < -1:
                performance_multiplier = max(0.5, win_rate)
            
            # Adjust for volatility
            if volatility > 5:  # High volatility
                performance_multiplier *= 0.8
            
            adjusted_risk = base_risk * performance_multiplier
            return max(0.005, min(0.05, adjusted_risk))  # Clamp between 0.5% and 5%
            
        except Exception as e:
            logger.error(f"Error adjusting risk: {e}")
            return base_risk
    
    def calculate_volatility_adjusted_stops(self, df: pd.DataFrame, 
                                          multiplier: float = 2.0) -> Tuple[float, float]:
        """Calculate volatility-adjusted stop loss and take profit levels"""
        try:
            # Calculate ATR
            atr = ta.volatility.average_true_range(df['high'], df['low'], df['close'], window=14)
            current_atr = atr.iloc[-1]
            current_price = df['close'].iloc[-1]
            
            # ATR-based stops
            atr_stop_distance = current_atr * multiplier
            
            stop_loss_long = current_price - atr_stop_distance
            stop_loss_short = current_price + atr_stop_distance
            
            take_profit_long = current_price + (atr_stop_distance * 2)  # 2:1 risk-reward
            take_profit_short = current_price - (atr_stop_distance * 2)
            
            return {
                'atr_value': current_atr,
                'stop_loss_long': stop_loss_long,
                'stop_loss_short': stop_loss_short,
                'take_profit_long': take_profit_long,
                'take_profit_short': take_profit_short,
                'atr_percentage': current_atr / current_price * 100
            }
            
        except Exception as e:
            logger.error(f"Error calculating volatility stops: {e}")
            return {}