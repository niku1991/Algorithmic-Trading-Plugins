import asyncio
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
import json
import pandas as pd
import numpy as np
from api.bitget_client import BitGetClient
from data.data_collector import DataCollector
from ai.feature_engineering import FeatureEngineer
from ai.prediction_models import EnsemblePredictionModel, AdvancedSignalGenerator
from analysis.technical_analysis import AdvancedTechnicalAnalysis, MarketRegimeDetection
from risk.risk_manager import AdvancedRiskManager, DynamicRiskAdjustment
from config.settings import Config

logger = logging.getLogger(__name__)

class IntelligentTradingEngine:
    def __init__(self):
        # Core components
        self.client = BitGetClient()
        self.data_collector = DataCollector()
        self.feature_engineer = FeatureEngineer()
        self.prediction_model = EnsemblePredictionModel()
        self.signal_generator = AdvancedSignalGenerator(self.prediction_model)
        self.technical_analyzer = AdvancedTechnicalAnalysis()
        self.regime_detector = MarketRegimeDetection()
        self.risk_manager = AdvancedRiskManager()
        self.dynamic_risk = DynamicRiskAdjustment()
        
        # Trading state
        self.is_running = False
        self.current_positions = {}
        self.account_balance = 0
        self.peak_balance = 0
        self.trading_symbols = Config.get_trading_pairs()
        self.active_orders = {}
        
        # Performance tracking
        self.trades_executed = 0
        self.total_pnl = 0
        self.session_start_time = datetime.now()
        
    async def initialize(self):
        """Initialize the trading engine"""
        try:
            logger.info("Initializing Intelligent Trading Engine...")
            
            # Check account balance
            balance_info = await self.client.get_account_balance()
            self.account_balance = balance_info['free']
            self.peak_balance = max(self.peak_balance, self.account_balance)
            
            if self.account_balance < 100:
                logger.error("Insufficient account balance for trading")
                return False
            
            # Load or train models
            await self._initialize_models()
            
            # Clear any existing positions if needed
            await self._check_existing_positions()
            
            logger.info(f"Trading engine initialized. Balance: ${self.account_balance:.2f}")
            return True
            
        except Exception as e:
            logger.error(f"Error initializing trading engine: {e}")
            return False
    
    async def _initialize_models(self):
        """Initialize or load AI models"""
        try:
            # Try to load existing models
            try:
                self.prediction_model.load_models('/workspace/bitget_ai_trader/models/ensemble_model')
                logger.info("Loaded existing models")
            except:
                logger.info("No existing models found, will train new ones")
            
            # If models not trained, train on initial data
            if not self.prediction_model.is_trained:
                await self._train_initial_models()
            
        except Exception as e:
            logger.error(f"Error initializing models: {e}")
    
    async def _train_initial_models(self):
        """Train models on initial historical data"""
        try:
            logger.info("Training initial AI models...")
            
            # Collect training data for main symbol
            main_symbol = Config.DEFAULT_SYMBOL
            data_dict = await self.data_collector.collect_multiple_timeframes(main_symbol)
            
            if not data_dict:
                logger.error("No training data available")
                return
            
            # Engineer features
            engineered_data = self.feature_engineer.engineer_features(data_dict, main_symbol)
            
            if engineered_data.empty:
                logger.error("Feature engineering failed")
                return
            
            # Prepare ML data
            X, y, feature_names = self.feature_engineer.prepare_ml_data(engineered_data)
            
            if len(X) < 100:
                logger.error("Insufficient training data")
                return
            
            # Train models
            performance = self.prediction_model.train_models(X, y, feature_names)
            
            # Save models
            self.prediction_model.save_models('/workspace/bitget_ai_trader/models/ensemble_model')
            
            logger.info(f"Model training completed. Performance: {performance}")
            
        except Exception as e:
            logger.error(f"Error training initial models: {e}")
    
    async def _check_existing_positions(self):
        """Check and manage existing positions"""
        try:
            positions = await self.client.get_positions()
            self.current_positions = {pos['symbol']: pos for pos in positions}
            
            logger.info(f"Found {len(positions)} existing positions")
            
        except Exception as e:
            logger.error(f"Error checking existing positions: {e}")
    
    async def analyze_market_opportunity(self, symbol: str) -> Dict[str, Any]:
        """Comprehensive market analysis for a symbol"""
        try:
            # Collect real-time data
            market_data = await self.data_collector.collect_real_time_data(symbol)
            
            # Get historical data for analysis
            historical_data = await self.data_collector.collect_multiple_timeframes(symbol)
            
            if not historical_data:
                return {'opportunity_score': 0, 'analysis': 'No data available'}
            
            # Engineer features
            features_df = self.feature_engineer.engineer_features(historical_data, symbol)
            
            if features_df.empty:
                return {'opportunity_score': 0, 'analysis': 'Feature engineering failed'}
            
            # Technical analysis
            technical_df = self.technical_analyzer.calculate_all_indicators(features_df)
            market_condition = self.technical_analyzer.get_current_market_condition(technical_df)
            
            # Market regime detection
            current_regime = self.regime_detector.detect_market_regime(technical_df)
            regime_strategy = self.regime_detector.get_regime_strategy(current_regime)
            
            # Get latest features for prediction
            latest_features = features_df.iloc[-1][self.feature_engineer.feature_columns].values
            
            # Generate AI signal
            signal = self.signal_generator.generate_trading_signal(
                latest_features, 
                market_data.get('price', 0)
            )
            
            # Calculate opportunity score
            opportunity_score = self._calculate_opportunity_score(
                signal, market_condition, current_regime
            )
            
            return {
                'symbol': symbol,
                'opportunity_score': opportunity_score,
                'signal': signal,
                'market_condition': market_condition,
                'regime': current_regime,
                'regime_strategy': regime_strategy,
                'market_data': market_data,
                'analysis_timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error analyzing market opportunity for {symbol}: {e}")
            return {'opportunity_score': 0, 'analysis': f'Error: {e}'}
    
    def _calculate_opportunity_score(self, signal: Dict, market_condition: Dict, 
                                   regime: str) -> float:
        """Calculate overall opportunity score (0-100)"""
        try:
            score = 0
            
            # AI prediction component (40%)
            confidence = signal.get('confidence', 0)
            prediction_strength = {'STRONG': 1.0, 'MEDIUM': 0.7, 'WEAK': 0.3}.get(
                signal.get('strength', 'WEAK'), 0.3
            )
            ai_score = confidence * prediction_strength * 40
            
            # Technical analysis component (30%)
            trend_strength = {'STRONG': 1.0, 'MEDIUM': 0.7, 'WEAK': 0.3}.get(
                market_condition.get('trend_strength', 'WEAK'), 0.3
            )
            momentum_strength = {'STRONG': 1.0, 'MEDIUM': 0.7, 'WEAK': 0.3}.get(
                market_condition.get('momentum_strength', 'WEAK'), 0.3
            )
            technical_score = (trend_strength + momentum_strength) / 2 * 30
            
            # Market regime component (20%)
            regime_scores = {
                'TRENDING_UP': 0.9,
                'TRENDING_DOWN': 0.9,
                'RANGING': 0.6,
                'HIGH_VOLATILITY': 0.7
            }
            regime_score = regime_scores.get(regime, 0.5) * 20
            
            # Risk-reward component (10%)
            risk_reward = signal.get('expected_return', 0) / 0.02  # Expected return / 2% risk
            risk_reward_score = min(risk_reward / 3, 1.0) * 10  # Normalize to max 3:1 ratio
            
            total_score = ai_score + technical_score + regime_score + risk_reward_score
            
            return min(100, max(0, total_score))
            
        except Exception as e:
            logger.error(f"Error calculating opportunity score: {e}")
            return 0
    
    async def execute_trade(self, opportunity: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a trade based on opportunity analysis"""
        try:
            symbol = opportunity['symbol']
            signal = opportunity['signal']
            
            # Validate trade with risk manager
            current_positions = await self.client.get_positions()
            validation = self.risk_manager.validate_trade(
                signal, self.account_balance, current_positions
            )
            
            if not validation['approved']:
                logger.info(f"Trade rejected: {validation['reason']}")
                return {'executed': False, 'reason': validation['reason']}
            
            # Prepare order parameters
            side = signal['signal'].lower()
            if side == 'hold':
                return {'executed': False, 'reason': 'Hold signal'}
            
            position_size = validation['position_size']
            leverage = validation['leverage']
            stop_loss = validation['stop_loss']
            take_profit = validation['take_profit']
            
            # Execute main order
            order_result = await self.client.place_market_order(
                symbol, side, position_size, leverage
            )
            
            if not order_result:
                return {'executed': False, 'reason': 'Order execution failed'}
            
            # Set stop loss and take profit orders
            opposite_side = 'sell' if side == 'buy' else 'buy'
            
            # Stop loss order
            stop_order = await self.client.place_limit_order(
                symbol, opposite_side, position_size, stop_loss
            )
            
            # Take profit order  
            profit_order = await self.client.place_limit_order(
                symbol, opposite_side, position_size, take_profit
            )
            
            # Record trade
            trade_record = {
                'symbol': symbol,
                'side': side,
                'size': position_size,
                'entry_price': signal['current_price'],
                'stop_loss': stop_loss,
                'take_profit': take_profit,
                'leverage': leverage,
                'confidence': signal['confidence'],
                'opportunity_score': opportunity['opportunity_score'],
                'timestamp': datetime.now().isoformat()
            }
            
            self.trades_executed += 1
            
            logger.info(f"Trade executed: {side.upper()} {position_size} {symbol} at {signal['current_price']}")
            
            return {
                'executed': True,
                'trade_details': trade_record,
                'main_order': order_result,
                'stop_order': stop_order,
                'profit_order': profit_order
            }
            
        except Exception as e:
            logger.error(f"Error executing trade: {e}")
            return {'executed': False, 'reason': f'Execution error: {e}'}
    
    async def manage_existing_positions(self):
        """Monitor and manage existing positions"""
        try:
            positions = await self.client.get_positions()
            
            for position in positions:
                symbol = position['symbol']
                
                # Get current market data
                market_data = await self.data_collector.collect_real_time_data(symbol)
                current_price = market_data.get('price', 0)
                
                if current_price == 0:
                    continue
                
                # Analyze current market condition
                historical_data = await self.data_collector.collect_multiple_timeframes(symbol)
                if historical_data:
                    features_df = self.feature_engineer.engineer_features(historical_data, symbol)
                    technical_df = self.technical_analyzer.calculate_all_indicators(features_df)
                    market_condition = self.technical_analyzer.get_current_market_condition(technical_df)
                else:
                    market_condition = {}
                
                # Check if position should be closed
                close_decision = self.risk_manager.should_close_position(
                    position, current_price, market_condition
                )
                
                if close_decision['should_close']:
                    logger.info(f"Closing position for {symbol}: {close_decision['reason']}")
                    await self.client.close_position(symbol)
                    
                    # Record trade result
                    self._record_position_close(position, current_price, close_decision['reason'])
                
                # Update stop loss if needed
                else:
                    volatility = market_condition.get('atr_percentage', 2) / 100
                    new_stop = self.risk_manager.update_stop_loss(position, current_price, volatility)
                    
                    if new_stop:
                        # Update stop loss order (implementation depends on broker API)
                        logger.info(f"Updated stop loss for {symbol} to {new_stop}")
            
        except Exception as e:
            logger.error(f"Error managing positions: {e}")
    
    def _record_position_close(self, position: Dict, exit_price: float, reason: str):
        """Record position closure for performance tracking"""
        try:
            entry_price = position.get('entryPrice', exit_price)
            side = position.get('side', 'long')
            size = position.get('size', 0)
            
            # Calculate PnL
            if side == 'long':
                pnl_percentage = (exit_price - entry_price) / entry_price * 100
            else:
                pnl_percentage = (entry_price - exit_price) / entry_price * 100
            
            pnl_amount = abs(size) * abs(exit_price - entry_price)
            
            trade_result = {
                'symbol': position['symbol'],
                'side': side,
                'size': abs(size),
                'entry_price': entry_price,
                'exit_price': exit_price,
                'pnl': pnl_amount if pnl_percentage > 0 else -pnl_amount,
                'pnl_percentage': pnl_percentage,
                'duration': 0,  # Would need position open time
                'close_reason': reason
            }
            
            self.risk_manager.record_trade(trade_result)
            self.total_pnl += trade_result['pnl']
            
        except Exception as e:
            logger.error(f"Error recording position close: {e}")
    
    async def scan_all_opportunities(self) -> List[Dict[str, Any]]:
        """Scan all symbols for trading opportunities"""
        try:
            opportunities = []
            
            # Analyze each symbol in parallel
            tasks = [self.analyze_market_opportunity(symbol) for symbol in self.trading_symbols]
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            for i, result in enumerate(results):
                if isinstance(result, dict) and result.get('opportunity_score', 0) > 0:
                    opportunities.append(result)
            
            # Sort by opportunity score
            opportunities.sort(key=lambda x: x['opportunity_score'], reverse=True)
            
            return opportunities
            
        except Exception as e:
            logger.error(f"Error scanning opportunities: {e}")
            return []
    
    async def execute_best_opportunities(self, max_trades: int = 3):
        """Execute trades for the best opportunities"""
        try:
            opportunities = await self.scan_all_opportunities()
            
            executed_trades = []
            trades_count = 0
            
            for opportunity in opportunities:
                if trades_count >= max_trades:
                    break
                
                # Check if opportunity score is high enough
                if opportunity['opportunity_score'] < 70:  # Minimum 70% score
                    continue
                
                # Check if we already have position in this symbol
                symbol = opportunity['symbol']
                if symbol in self.current_positions:
                    continue
                
                # Execute trade
                execution_result = await self.execute_trade(opportunity)
                
                if execution_result['executed']:
                    executed_trades.append(execution_result)
                    trades_count += 1
                    
                    # Update current positions
                    self.current_positions[symbol] = execution_result['trade_details']
                
                # Small delay between trades
                await asyncio.sleep(1)
            
            return executed_trades
            
        except Exception as e:
            logger.error(f"Error executing opportunities: {e}")
            return []
    
    async def run_trading_cycle(self):
        """Run one complete trading cycle"""
        try:
            logger.info("Running trading cycle...")
            
            # Update account balance
            balance_info = await self.client.get_account_balance()
            self.account_balance = balance_info['free']
            self.peak_balance = max(self.peak_balance, self.account_balance)
            
            # Emergency stop check
            emergency_check = self.risk_manager.emergency_stop_check(
                self.account_balance, self.peak_balance
            )
            
            if emergency_check['emergency_stop']:
                logger.critical(f"EMERGENCY STOP TRIGGERED: {emergency_check['conditions']}")
                await self._emergency_stop()
                return
            
            # Manage existing positions
            await self.manage_existing_positions()
            
            # Look for new opportunities
            if len(self.current_positions) < Config.MAX_CONCURRENT_POSITIONS:
                await self.execute_best_opportunities(
                    max_trades=Config.MAX_CONCURRENT_POSITIONS - len(self.current_positions)
                )
            
            # Update performance metrics
            self._update_performance_metrics()
            
        except Exception as e:
            logger.error(f"Error in trading cycle: {e}")
    
    async def _emergency_stop(self):
        """Emergency stop - close all positions"""
        try:
            logger.critical("Executing emergency stop - closing all positions")
            
            for symbol in self.current_positions:
                await self.client.close_position(symbol)
            
            self.current_positions.clear()
            self.is_running = False
            
        except Exception as e:
            logger.error(f"Error in emergency stop: {e}")
    
    def _update_performance_metrics(self):
        """Update performance tracking metrics"""
        try:
            session_duration = datetime.now() - self.session_start_time
            
            performance = {
                'session_duration_hours': session_duration.total_seconds() / 3600,
                'trades_executed': self.trades_executed,
                'total_pnl': self.total_pnl,
                'account_balance': self.account_balance,
                'active_positions': len(self.current_positions),
                'risk_metrics': self.risk_manager.get_risk_metrics()
            }
            
            # Log performance summary
            if self.trades_executed > 0:
                avg_pnl_per_trade = self.total_pnl / self.trades_executed
                logger.info(f"Performance: {self.trades_executed} trades, "
                          f"${self.total_pnl:.2f} PnL, "
                          f"${avg_pnl_per_trade:.2f} avg per trade")
            
        except Exception as e:
            logger.error(f"Error updating performance metrics: {e}")
    
    async def start_trading(self):
        """Start the automated trading engine"""
        try:
            if not await self.initialize():
                logger.error("Failed to initialize trading engine")
                return
            
            self.is_running = True
            logger.info("🚀 Intelligent Trading Engine started!")
            
            while self.is_running:
                try:
                    await self.run_trading_cycle()
                    
                    # Wait before next cycle (adjust based on strategy)
                    await asyncio.sleep(60)  # 1 minute between cycles
                    
                except KeyboardInterrupt:
                    logger.info("Received stop signal")
                    break
                except Exception as e:
                    logger.error(f"Error in trading loop: {e}")
                    await asyncio.sleep(30)  # Wait before retrying
            
            logger.info("Trading engine stopped")
            
        except Exception as e:
            logger.error(f"Error starting trading engine: {e}")
    
    async def stop_trading(self):
        """Stop the trading engine gracefully"""
        try:
            logger.info("Stopping trading engine...")
            self.is_running = False
            
            # Close all open positions (optional)
            # for symbol in self.current_positions:
            #     await self.client.close_position(symbol)
            
            logger.info("Trading engine stopped successfully")
            
        except Exception as e:
            logger.error(f"Error stopping trading engine: {e}")
    
    def get_status(self) -> Dict[str, Any]:
        """Get current trading engine status"""
        return {
            'is_running': self.is_running,
            'account_balance': self.account_balance,
            'active_positions': len(self.current_positions),
            'trades_executed': self.trades_executed,
            'total_pnl': self.total_pnl,
            'session_duration': str(datetime.now() - self.session_start_time),
            'model_trained': self.prediction_model.is_trained,
            'risk_metrics': self.risk_manager.get_risk_metrics()
        }