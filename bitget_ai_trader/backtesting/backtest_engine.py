import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Any
import logging
from dataclasses import dataclass
from ai.feature_engineering import FeatureEngineer
from ai.prediction_models import EnsemblePredictionModel, AdvancedSignalGenerator
from analysis.technical_analysis import AdvancedTechnicalAnalysis, MarketRegimeDetection
from risk.risk_manager import AdvancedRiskManager

logger = logging.getLogger(__name__)

@dataclass
class Trade:
    symbol: str
    entry_time: datetime
    exit_time: datetime
    side: str
    entry_price: float
    exit_price: float
    size: float
    leverage: int
    pnl: float
    pnl_percentage: float
    confidence: float
    reason: str

class BacktestEngine:
    def __init__(self):
        self.feature_engineer = FeatureEngineer()
        self.prediction_model = EnsemblePredictionModel()
        self.signal_generator = AdvancedSignalGenerator(self.prediction_model)
        self.technical_analyzer = AdvancedTechnicalAnalysis()
        self.regime_detector = MarketRegimeDetection()
        self.risk_manager = AdvancedRiskManager()
        
        # Backtest state
        self.initial_balance = 10000  # $10,000 starting balance
        self.current_balance = self.initial_balance
        self.peak_balance = self.initial_balance
        self.trades = []
        self.positions = {}
        self.daily_pnl = {}
        
        # Trading parameters
        self.commission_rate = 0.0006  # 0.06% taker fee
        self.slippage = 0.0001  # 0.01% slippage
        
    async def prepare_backtest_data(self, symbol: str, start_date: str, end_date: str) -> pd.DataFrame:
        """Prepare comprehensive data for backtesting"""
        try:
            logger.info(f"Preparing backtest data for {symbol} from {start_date} to {end_date}")
            
            # In a real implementation, you would fetch historical data
            # For this demo, we'll simulate data preparation
            
            # Create sample data structure
            date_range = pd.date_range(start=start_date, end=end_date, freq='1min')
            
            # Simulate OHLCV data (replace with actual data fetching)
            np.random.seed(42)
            base_price = 50000  # Starting price for BTC
            
            prices = []
            for i in range(len(date_range)):
                # Random walk with slight upward bias
                change = np.random.normal(0.0001, 0.002)  # Small changes
                if i == 0:
                    price = base_price
                else:
                    price = prices[-1] * (1 + change)
                prices.append(price)
            
            # Create OHLCV data
            df = pd.DataFrame(index=date_range)
            df['close'] = prices
            df['open'] = df['close'].shift(1).fillna(df['close'])
            df['high'] = df[['open', 'close']].max(axis=1) * (1 + np.random.uniform(0, 0.001, len(df)))
            df['low'] = df[['open', 'close']].min(axis=1) * (1 - np.random.uniform(0, 0.001, len(df)))
            df['volume'] = np.random.uniform(100, 1000, len(df))
            
            # Engineer features
            engineered_data = self.feature_engineer.engineer_features({'1m': df}, symbol)
            
            # Add technical indicators
            technical_data = self.technical_analyzer.calculate_all_indicators(engineered_data)
            
            logger.info(f"Prepared {len(technical_data)} data points for backtesting")
            return technical_data
            
        except Exception as e:
            logger.error(f"Error preparing backtest data: {e}")
            return pd.DataFrame()
    
    def train_models_for_backtest(self, df: pd.DataFrame):
        """Train models on historical data for backtesting"""
        try:
            logger.info("Training models for backtesting...")
            
            # Use first 70% for training
            train_size = int(len(df) * 0.7)
            train_data = df.iloc[:train_size]
            
            # Prepare training data
            X, y, feature_names = self.feature_engineer.prepare_ml_data(train_data)
            
            if len(X) < 100:
                logger.error("Insufficient training data for backtesting")
                return False
            
            # Train models
            self.prediction_model.train_models(X, y, feature_names)
            
            logger.info("Models trained successfully for backtesting")
            return True
            
        except Exception as e:
            logger.error(f"Error training models for backtest: {e}")
            return False
    
    def simulate_trade_execution(self, signal: Dict, current_price: float, 
                               timestamp: datetime) -> Optional[Trade]:
        """Simulate trade execution with realistic conditions"""
        try:
            if signal['signal'] == 'HOLD':
                return None
            
            # Validate trade
            validation = self.risk_manager.validate_trade(
                signal, self.current_balance, list(self.positions.values())
            )
            
            if not validation['approved']:
                return None
            
            # Apply slippage
            if signal['signal'] == 'BUY':
                execution_price = current_price * (1 + self.slippage)
            else:
                execution_price = current_price * (1 - self.slippage)
            
            # Calculate position size
            position_size = validation['position_size']
            leverage = validation['leverage']
            
            # Apply commission
            commission = position_size * execution_price * self.commission_rate
            self.current_balance -= commission
            
            # Create trade record
            trade = Trade(
                symbol=signal.get('symbol', 'BTC/USDT:USDT'),
                entry_time=timestamp,
                exit_time=timestamp,  # Will be updated when closed
                side=signal['signal'].lower(),
                entry_price=execution_price,
                exit_price=0,  # Will be updated when closed
                size=position_size,
                leverage=leverage,
                pnl=0,  # Will be calculated when closed
                pnl_percentage=0,
                confidence=signal['confidence'],
                reason='AI Signal'
            )
            
            # Add to positions
            self.positions[timestamp] = trade
            
            return trade
            
        except Exception as e:
            logger.error(f"Error simulating trade execution: {e}")
            return None
    
    def check_position_exits(self, current_price: float, timestamp: datetime, 
                           market_condition: Dict) -> List[Trade]:
        """Check if any positions should be closed"""
        closed_trades = []
        
        positions_to_close = []
        
        for entry_time, position in self.positions.items():
            # Calculate current PnL
            if position.side == 'buy':
                current_return = (current_price - position.entry_price) / position.entry_price
            else:
                current_return = (position.entry_price - current_price) / position.entry_price
            
            should_close = False
            close_reason = ''
            
            # Stop loss check
            if current_return < -0.02:  # 2% stop loss
                should_close = True
                close_reason = 'Stop Loss'
            
            # Take profit check
            elif current_return > 0.04:  # 4% take profit
                should_close = True
                close_reason = 'Take Profit'
            
            # Time-based exit (max 4 hours)
            elif (timestamp - position.entry_time).total_seconds() > 14400:
                should_close = True
                close_reason = 'Time Exit'
            
            # Trend reversal exit
            elif market_condition.get('trend_direction') != ('BULLISH' if position.side == 'buy' else 'BEARISH'):
                if abs(current_return) > 0.005:  # Only if some movement
                    should_close = True
                    close_reason = 'Trend Reversal'
            
            if should_close:
                # Apply slippage for exit
                if position.side == 'buy':
                    exit_price = current_price * (1 - self.slippage)
                else:
                    exit_price = current_price * (1 + self.slippage)
                
                # Calculate final PnL
                if position.side == 'buy':
                    pnl_percentage = (exit_price - position.entry_price) / position.entry_price * 100
                else:
                    pnl_percentage = (position.entry_price - exit_price) / position.entry_price * 100
                
                pnl_amount = position.size * abs(exit_price - position.entry_price) * position.leverage
                if pnl_percentage < 0:
                    pnl_amount = -pnl_amount
                
                # Apply commission for exit
                commission = position.size * exit_price * self.commission_rate
                pnl_amount -= commission
                
                # Update trade record
                position.exit_time = timestamp
                position.exit_price = exit_price
                position.pnl = pnl_amount
                position.pnl_percentage = pnl_percentage
                position.reason = close_reason
                
                # Update balance
                self.current_balance += pnl_amount
                self.peak_balance = max(self.peak_balance, self.current_balance)
                
                closed_trades.append(position)
                positions_to_close.append(entry_time)
        
        # Remove closed positions
        for entry_time in positions_to_close:
            del self.positions[entry_time]
        
        return closed_trades
    
    async def run_backtest(self, symbol: str, start_date: str, end_date: str) -> Dict[str, Any]:
        """Run complete backtest"""
        try:
            logger.info(f"Starting backtest for {symbol} from {start_date} to {end_date}")
            
            # Prepare data
            df = await self.prepare_backtest_data(symbol, start_date, end_date)
            
            if df.empty:
                return {'error': 'No data available for backtesting'}
            
            # Train models
            if not self.train_models_for_backtest(df):
                return {'error': 'Model training failed'}
            
            # Reset backtest state
            self.current_balance = self.initial_balance
            self.peak_balance = self.initial_balance
            self.trades = []
            self.positions = {}
            self.daily_pnl = {}
            
            # Run backtest simulation
            logger.info("Running backtest simulation...")
            
            # Start from after training period
            start_idx = int(len(df) * 0.7)
            
            for i in range(start_idx, len(df)):
                current_row = df.iloc[i]
                current_price = current_row['close']
                timestamp = df.index[i]
                
                # Get market condition
                market_condition = self.technical_analyzer.get_current_market_condition(
                    df.iloc[:i+1]
                )
                
                # Check position exits first
                closed_trades = self.check_position_exits(current_price, timestamp, market_condition)
                self.trades.extend(closed_trades)
                
                # Generate new signal if not at position limit
                if len(self.positions) < 3:  # Max 3 concurrent positions
                    # Get features for prediction
                    feature_cols = [col for col in df.columns 
                                  if not col.startswith('target_') 
                                  and col not in ['open', 'high', 'low', 'close', 'volume']]
                    
                    if i >= 100:  # Need enough history
                        features = df.iloc[i][feature_cols].values
                        
                        # Generate signal
                        signal = self.signal_generator.generate_trading_signal(features, current_price)
                        signal['symbol'] = symbol
                        
                        # Simulate trade execution
                        new_trade = self.simulate_trade_execution(signal, current_price, timestamp)
                        
                        if new_trade:
                            logger.debug(f"New position: {signal['signal']} at {current_price}")
                
                # Track daily PnL
                date_key = timestamp.date()
                if date_key not in self.daily_pnl:
                    self.daily_pnl[date_key] = 0
            
            # Close any remaining positions
            final_price = df['close'].iloc[-1]
            final_timestamp = df.index[-1]
            
            for entry_time, position in list(self.positions.items()):
                # Force close remaining positions
                if position.side == 'buy':
                    exit_price = final_price * (1 - self.slippage)
                    pnl_percentage = (exit_price - position.entry_price) / position.entry_price * 100
                else:
                    exit_price = final_price * (1 + self.slippage)
                    pnl_percentage = (position.entry_price - exit_price) / position.entry_price * 100
                
                pnl_amount = position.size * abs(exit_price - position.entry_price) * position.leverage
                if pnl_percentage < 0:
                    pnl_amount = -pnl_amount
                
                position.exit_time = final_timestamp
                position.exit_price = exit_price
                position.pnl = pnl_amount
                position.pnl_percentage = pnl_percentage
                position.reason = 'Backtest End'
                
                self.current_balance += pnl_amount
                self.trades.append(position)
            
            self.positions.clear()
            
            # Calculate backtest results
            results = self.calculate_backtest_results()
            
            logger.info(f"Backtest completed: {len(self.trades)} trades, "
                      f"${results['total_pnl']:.2f} PnL, "
                      f"{results['win_rate']:.2%} win rate")
            
            return results
            
        except Exception as e:
            logger.error(f"Error running backtest: {e}")
            return {'error': f'Backtest failed: {e}'}
    
    def calculate_backtest_results(self) -> Dict[str, Any]:
        """Calculate comprehensive backtest performance metrics"""
        try:
            if not self.trades:
                return {'error': 'No trades executed during backtest'}
            
            trades_df = pd.DataFrame([
                {
                    'entry_time': trade.entry_time,
                    'exit_time': trade.exit_time,
                    'symbol': trade.symbol,
                    'side': trade.side,
                    'entry_price': trade.entry_price,
                    'exit_price': trade.exit_price,
                    'size': trade.size,
                    'leverage': trade.leverage,
                    'pnl': trade.pnl,
                    'pnl_percentage': trade.pnl_percentage,
                    'confidence': trade.confidence,
                    'reason': trade.reason,
                    'duration': (trade.exit_time - trade.entry_time).total_seconds() / 3600
                }
                for trade in self.trades
            ])
            
            # Basic metrics
            total_trades = len(trades_df)
            winning_trades = len(trades_df[trades_df['pnl'] > 0])
            losing_trades = len(trades_df[trades_df['pnl'] < 0])
            
            win_rate = winning_trades / total_trades if total_trades > 0 else 0
            
            total_pnl = trades_df['pnl'].sum()
            avg_pnl_per_trade = total_pnl / total_trades if total_trades > 0 else 0
            
            # Win/Loss analysis
            avg_win = trades_df[trades_df['pnl'] > 0]['pnl'].mean() if winning_trades > 0 else 0
            avg_loss = trades_df[trades_df['pnl'] < 0]['pnl'].mean() if losing_trades > 0 else 0
            
            largest_win = trades_df['pnl'].max()
            largest_loss = trades_df['pnl'].min()
            
            # Profit factor
            total_wins = trades_df[trades_df['pnl'] > 0]['pnl'].sum()
            total_losses = abs(trades_df[trades_df['pnl'] < 0]['pnl'].sum())
            profit_factor = total_wins / total_losses if total_losses > 0 else float('inf')
            
            # Returns and risk metrics
            final_balance = self.current_balance
            total_return = (final_balance - self.initial_balance) / self.initial_balance
            
            # Calculate daily returns for Sharpe ratio
            trades_df['date'] = trades_df['exit_time'].dt.date
            daily_pnl = trades_df.groupby('date')['pnl'].sum()
            daily_returns = daily_pnl / self.initial_balance
            
            sharpe_ratio = daily_returns.mean() / daily_returns.std() * np.sqrt(365) if daily_returns.std() > 0 else 0
            
            # Maximum drawdown
            cumulative_pnl = trades_df['pnl'].cumsum()
            running_max = cumulative_pnl.expanding().max()
            drawdown = cumulative_pnl - running_max
            max_drawdown = drawdown.min()
            max_drawdown_percentage = max_drawdown / self.initial_balance
            
            # Additional metrics
            avg_trade_duration = trades_df['duration'].mean()
            
            # Confidence analysis
            high_confidence_trades = trades_df[trades_df['confidence'] > 0.8]
            high_conf_win_rate = len(high_confidence_trades[high_confidence_trades['pnl'] > 0]) / len(high_confidence_trades) if len(high_confidence_trades) > 0 else 0
            
            results = {
                'backtest_summary': {
                    'start_balance': self.initial_balance,
                    'final_balance': final_balance,
                    'total_pnl': total_pnl,
                    'total_return_percentage': total_return * 100,
                    'peak_balance': self.peak_balance
                },
                'trade_statistics': {
                    'total_trades': total_trades,
                    'winning_trades': winning_trades,
                    'losing_trades': losing_trades,
                    'win_rate': win_rate,
                    'avg_pnl_per_trade': avg_pnl_per_trade,
                    'avg_win': avg_win,
                    'avg_loss': avg_loss,
                    'largest_win': largest_win,
                    'largest_loss': largest_loss,
                    'profit_factor': profit_factor,
                    'avg_trade_duration_hours': avg_trade_duration
                },
                'risk_metrics': {
                    'max_drawdown': max_drawdown,
                    'max_drawdown_percentage': max_drawdown_percentage * 100,
                    'sharpe_ratio': sharpe_ratio,
                    'volatility': daily_returns.std() * np.sqrt(365) if len(daily_returns) > 1 else 0
                },
                'ai_performance': {
                    'high_confidence_trades': len(high_confidence_trades),
                    'high_confidence_win_rate': high_conf_win_rate,
                    'avg_confidence': trades_df['confidence'].mean(),
                    'model_accuracy': win_rate  # Simplified accuracy metric
                },
                'detailed_trades': trades_df.to_dict('records')
            }
            
            return results
            
        except Exception as e:
            logger.error(f"Error calculating backtest results: {e}")
            return {'error': f'Results calculation failed: {e}'}
    
    def generate_backtest_report(self, results: Dict[str, Any]) -> str:
        """Generate a comprehensive backtest report"""
        try:
            if 'error' in results:
                return f"Backtest Error: {results['error']}"
            
            summary = results['backtest_summary']
            trades = results['trade_statistics']
            risk = results['risk_metrics']
            ai_perf = results['ai_performance']
            
            report = f"""
🤖 AI TRADING SYSTEM BACKTEST REPORT
=====================================

📊 PERFORMANCE SUMMARY
----------------------
Initial Balance:     ${summary['start_balance']:,.2f}
Final Balance:       ${summary['final_balance']:,.2f}
Total PnL:           ${summary['total_pnl']:,.2f}
Total Return:        {summary['total_return_percentage']:.2f}%
Peak Balance:        ${summary['peak_balance']:,.2f}

📈 TRADE STATISTICS
-------------------
Total Trades:        {trades['total_trades']}
Winning Trades:      {trades['winning_trades']}
Losing Trades:       {trades['losing_trades']}
Win Rate:            {trades['win_rate']:.2%}
Profit Factor:       {trades['profit_factor']:.2f}

Average Win:         ${trades['avg_win']:.2f}
Average Loss:        ${trades['avg_loss']:.2f}
Largest Win:         ${trades['largest_win']:.2f}
Largest Loss:        ${trades['largest_loss']:.2f}
Avg Trade Duration:  {trades['avg_trade_duration_hours']:.1f} hours

⚠️ RISK METRICS
----------------
Max Drawdown:        ${risk['max_drawdown']:.2f} ({risk['max_drawdown_percentage']:.2f}%)
Sharpe Ratio:        {risk['sharpe_ratio']:.2f}
Volatility:          {risk['volatility']:.2%}

🧠 AI PERFORMANCE
-----------------
High Confidence Trades:     {ai_perf['high_confidence_trades']}
High Conf. Win Rate:        {ai_perf['high_confidence_win_rate']:.2%}
Average Confidence:         {ai_perf['avg_confidence']:.2%}
Model Accuracy:             {ai_perf['model_accuracy']:.2%}

🎯 PERFORMANCE RATING
---------------------
"""
            
            # Calculate overall rating
            rating_score = 0
            
            if trades['win_rate'] > 0.6:
                rating_score += 25
            elif trades['win_rate'] > 0.5:
                rating_score += 15
            
            if trades['profit_factor'] > 2.0:
                rating_score += 25
            elif trades['profit_factor'] > 1.5:
                rating_score += 15
            
            if risk['sharpe_ratio'] > 1.5:
                rating_score += 25
            elif risk['sharpe_ratio'] > 1.0:
                rating_score += 15
            
            if abs(risk['max_drawdown_percentage']) < 10:
                rating_score += 25
            elif abs(risk['max_drawdown_percentage']) < 15:
                rating_score += 15
            
            if rating_score >= 80:
                rating = "🌟 EXCELLENT"
            elif rating_score >= 60:
                rating = "👍 GOOD"
            elif rating_score >= 40:
                rating = "⚠️ FAIR"
            else:
                rating = "❌ POOR"
            
            report += f"Overall Rating: {rating} ({rating_score}/100)\n"
            
            return report
            
        except Exception as e:
            logger.error(f"Error generating backtest report: {e}")
            return "Error generating backtest report"
    
    async def optimize_parameters(self, symbol: str, start_date: str, end_date: str) -> Dict[str, Any]:
        """Optimize trading parameters using grid search"""
        try:
            logger.info("Starting parameter optimization...")
            
            # Parameter ranges to test
            risk_levels = [0.01, 0.015, 0.02, 0.025, 0.03]
            confidence_thresholds = [0.6, 0.65, 0.7, 0.75, 0.8]
            stop_loss_levels = [0.015, 0.02, 0.025, 0.03]
            take_profit_levels = [0.03, 0.04, 0.05, 0.06]
            
            best_params = {}
            best_score = -float('inf')
            optimization_results = []
            
            # Test parameter combinations (simplified grid search)
            for risk in risk_levels[:3]:  # Limit combinations for demo
                for conf_thresh in confidence_thresholds[:3]:
                    for stop_loss in stop_loss_levels[:2]:
                        for take_profit in take_profit_levels[:2]:
                            # Update parameters temporarily
                            original_risk = self.risk_manager.max_risk_per_trade
                            self.risk_manager.max_risk_per_trade = risk
                            
                            # Run backtest with these parameters
                            results = await self.run_backtest(symbol, start_date, end_date)
                            
                            if 'error' not in results:
                                # Calculate optimization score
                                score = self._calculate_optimization_score(results)
                                
                                optimization_results.append({
                                    'parameters': {
                                        'risk_per_trade': risk,
                                        'confidence_threshold': conf_thresh,
                                        'stop_loss': stop_loss,
                                        'take_profit': take_profit
                                    },
                                    'score': score,
                                    'results': results
                                })
                                
                                if score > best_score:
                                    best_score = score
                                    best_params = {
                                        'risk_per_trade': risk,
                                        'confidence_threshold': conf_thresh,
                                        'stop_loss': stop_loss,
                                        'take_profit': take_profit
                                    }
                            
                            # Restore original parameters
                            self.risk_manager.max_risk_per_trade = original_risk
            
            return {
                'best_parameters': best_params,
                'best_score': best_score,
                'optimization_results': sorted(optimization_results, key=lambda x: x['score'], reverse=True)[:10]
            }
            
        except Exception as e:
            logger.error(f"Error in parameter optimization: {e}")
            return {'error': f'Optimization failed: {e}'}
    
    def _calculate_optimization_score(self, results: Dict[str, Any]) -> float:
        """Calculate optimization score for parameter tuning"""
        try:
            trades = results['trade_statistics']
            risk = results['risk_metrics']
            
            # Weighted score calculation
            score = 0
            
            # Profit factor (30%)
            score += min(trades['profit_factor'] / 3, 1) * 30
            
            # Win rate (25%)
            score += trades['win_rate'] * 25
            
            # Sharpe ratio (25%)
            score += min(risk['sharpe_ratio'] / 2, 1) * 25
            
            # Drawdown penalty (20%)
            drawdown_penalty = max(0, 1 - abs(risk['max_drawdown_percentage']) / 20)
            score += drawdown_penalty * 20
            
            return score
            
        except Exception as e:
            logger.error(f"Error calculating optimization score: {e}")
            return 0