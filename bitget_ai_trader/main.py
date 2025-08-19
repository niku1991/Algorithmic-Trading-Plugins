#!/usr/bin/env python3
"""
BitGet AI Trading System - Main Entry Point
==========================================

Advanced AI-powered trading system for BitGet futures markets.
Features:
- Multi-model ensemble AI predictions
- Advanced technical analysis
- Sophisticated risk management
- Real-time monitoring and alerts
- Web-based dashboard
- Comprehensive backtesting

Author: AI Trading System
Version: 1.0.0
"""

import asyncio
import logging
import sys
import os
from datetime import datetime
import argparse
from typing import Dict, Any

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('bitget_trader.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)

# Import our modules
from trading.trading_engine import IntelligentTradingEngine
from backtesting.backtest_engine import BacktestEngine
from monitoring.alerts import AlertSystem, PerformanceMonitor, MarketConditionMonitor
from data.data_collector import DataCollector
from config.settings import Config

class BitGetAITrader:
    def __init__(self):
        self.trading_engine = IntelligentTradingEngine()
        self.backtest_engine = BacktestEngine()
        self.alert_system = AlertSystem()
        self.data_collector = DataCollector()
        self.performance_monitor = PerformanceMonitor(self.alert_system)
        self.market_monitor = MarketConditionMonitor(self.alert_system)
        
        self.is_running = False
        
    async def start_live_trading(self):
        """Start live trading with full monitoring"""
        try:
            logger.info("🚀 Starting BitGet AI Trading System...")
            
            # Send startup notification
            await self.alert_system.send_system_alert('STARTUP', {
                'balance': 10000,  # Would get real balance
                'symbols': len(Config.get_trading_pairs()),
                'models_loaded': True
            })
            
            self.is_running = True
            
            # Start monitoring tasks
            monitoring_tasks = [
                self.performance_monitor.monitor_trading_performance(self.trading_engine),
                self.market_monitor.monitor_market_conditions(self.data_collector),
                self.data_collector.run_continuous_collection()
            ]
            
            # Start trading engine
            trading_task = self.trading_engine.start_trading()
            
            # Run all tasks concurrently
            await asyncio.gather(
                trading_task,
                *monitoring_tasks,
                return_exceptions=True
            )
            
        except KeyboardInterrupt:
            logger.info("Received shutdown signal")
            await self.shutdown()
        except Exception as e:
            logger.error(f"Error in live trading: {e}")
            await self.alert_system.send_system_alert('ERROR', {
                'error': str(e),
                'component': 'Main Trading Loop'
            })
    
    async def run_backtest(self, symbol: str, start_date: str, end_date: str):
        """Run comprehensive backtest"""
        try:
            logger.info(f"🔍 Running backtest for {symbol} from {start_date} to {end_date}")
            
            # Run backtest
            results = await self.backtest_engine.run_backtest(symbol, start_date, end_date)
            
            if 'error' not in results:
                # Generate and display report
                report = self.backtest_engine.generate_backtest_report(results)
                print(report)
                
                # Save results
                with open(f'backtest_results_{symbol}_{start_date}_{end_date}.json', 'w') as f:
                    json.dump(results, f, indent=2, default=str)
                
                logger.info("Backtest completed successfully!")
            else:
                logger.error(f"Backtest failed: {results['error']}")
            
        except Exception as e:
            logger.error(f"Error running backtest: {e}")
    
    async def optimize_strategy(self, symbol: str, start_date: str, end_date: str):
        """Run strategy optimization"""
        try:
            logger.info(f"🎯 Optimizing strategy for {symbol}")
            
            optimization_results = await self.backtest_engine.optimize_parameters(
                symbol, start_date, end_date
            )
            
            if 'error' not in optimization_results:
                best_params = optimization_results['best_parameters']
                best_score = optimization_results['best_score']
                
                logger.info(f"✅ Optimization completed!")
                logger.info(f"Best Score: {best_score:.2f}")
                logger.info(f"Best Parameters: {best_params}")
                
                # Save optimization results
                with open(f'optimization_results_{symbol}.json', 'w') as f:
                    json.dump(optimization_results, f, indent=2, default=str)
            else:
                logger.error(f"Optimization failed: {optimization_results['error']}")
            
        except Exception as e:
            logger.error(f"Error in strategy optimization: {e}")
    
    async def run_analysis_only(self):
        """Run market analysis without trading"""
        try:
            logger.info("📊 Running market analysis mode...")
            
            while True:
                # Analyze all symbols
                opportunities = await self.trading_engine.scan_all_opportunities()
                
                if opportunities:
                    logger.info("🎯 Top Market Opportunities:")
                    for i, opp in enumerate(opportunities[:5]):
                        logger.info(f"{i+1}. {opp['symbol']} - Score: {opp['opportunity_score']:.1f}/100")
                        logger.info(f"   Signal: {opp['signal']['signal']} (Confidence: {opp['signal']['confidence']:.1%})")
                        logger.info(f"   Regime: {opp['regime']}")
                
                await asyncio.sleep(300)  # Analyze every 5 minutes
                
        except KeyboardInterrupt:
            logger.info("Analysis mode stopped")
        except Exception as e:
            logger.error(f"Error in analysis mode: {e}")
    
    async def shutdown(self):
        """Graceful shutdown"""
        try:
            logger.info("🛑 Shutting down AI Trading System...")
            
            self.is_running = False
            
            # Stop trading engine
            await self.trading_engine.stop_trading()
            
            # Stop monitoring
            self.performance_monitor.stop_monitoring()
            self.market_monitor.stop_monitoring()
            
            # Send shutdown notification
            await self.alert_system.send_system_alert('SHUTDOWN', {
                'final_balance': self.trading_engine.account_balance,
                'total_trades': self.trading_engine.trades_executed,
                'session_pnl': self.trading_engine.total_pnl,
                'duration': str(datetime.now() - self.trading_engine.session_start_time)
            })
            
            logger.info("✅ Shutdown completed")
            
        except Exception as e:
            logger.error(f"Error during shutdown: {e}")

async def main():
    """Main application entry point"""
    parser = argparse.ArgumentParser(description='BitGet AI Trading System')
    parser.add_argument('--mode', choices=['live', 'backtest', 'optimize', 'analyze', 'dashboard'], 
                       default='live', help='Running mode')
    parser.add_argument('--symbol', default='BTC/USDT:USDT', help='Trading symbol')
    parser.add_argument('--start-date', default='2024-01-01', help='Start date for backtest/optimization')
    parser.add_argument('--end-date', default='2024-12-01', help='End date for backtest/optimization')
    parser.add_argument('--config', help='Custom configuration file')
    
    args = parser.parse_args()
    
    # Initialize the AI trader
    ai_trader = BitGetAITrader()
    
    try:
        if args.mode == 'live':
            logger.info("🤖 Starting LIVE TRADING mode")
            await ai_trader.start_live_trading()
            
        elif args.mode == 'backtest':
            logger.info("🔍 Starting BACKTEST mode")
            await ai_trader.run_backtest(args.symbol, args.start_date, args.end_date)
            
        elif args.mode == 'optimize':
            logger.info("🎯 Starting OPTIMIZATION mode")
            await ai_trader.optimize_strategy(args.symbol, args.start_date, args.end_date)
            
        elif args.mode == 'analyze':
            logger.info("📊 Starting ANALYSIS mode")
            await ai_trader.run_analysis_only()
            
        elif args.mode == 'dashboard':
            logger.info("🌐 Starting DASHBOARD mode")
            # Import and run Streamlit dashboard
            os.system("streamlit run web/dashboard.py --server.port 8501")
            
    except KeyboardInterrupt:
        logger.info("Received interrupt signal")
    except Exception as e:
        logger.error(f"Fatal error: {e}")
    finally:
        await ai_trader.shutdown()

if __name__ == "__main__":
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        sys.exit(1)
    
    # Run the application
    asyncio.run(main())