#!/usr/bin/env python3
"""
Quick Start Example for BitGet AI Trading System

This example demonstrates how to:
1. Initialize the trading system
2. Run market analysis
3. Generate trading signals
4. Execute backtests

Run this after setting up your API keys!
"""

import asyncio
import sys
import os
from datetime import datetime, timedelta

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from trading.trading_engine import IntelligentTradingEngine
from backtesting.backtest_engine import BacktestEngine
from data.data_collector import DataCollector
from config.settings import Config

async def demo_market_analysis():
    """Demonstrate market analysis capabilities"""
    print("🔍 Running Market Analysis Demo...")
    
    try:
        # Initialize trading engine
        engine = IntelligentTradingEngine()
        
        # Analyze market opportunities
        print("\n📊 Scanning market opportunities...")
        opportunities = await engine.scan_all_opportunities()
        
        print(f"\n🎯 Found {len(opportunities)} trading opportunities:")
        
        for i, opp in enumerate(opportunities[:5]):  # Show top 5
            signal = opp['signal']
            print(f"\n{i+1}. {opp['symbol']}")
            print(f"   📈 Signal: {signal['signal']} (Confidence: {signal['confidence']:.1%})")
            print(f"   💪 Strength: {signal['strength']}")
            print(f"   🎯 Score: {opp['opportunity_score']:.1f}/100")
            print(f"   📊 Regime: {opp['regime']}")
            print(f"   💰 Expected Return: {signal['expected_return']:.2%}")
        
        if not opportunities:
            print("   No significant opportunities found at the moment.")
        
    except Exception as e:
        print(f"❌ Error in market analysis: {e}")

async def demo_backtesting():
    """Demonstrate backtesting capabilities"""
    print("\n🔍 Running Backtesting Demo...")
    
    try:
        backtest_engine = BacktestEngine()
        
        # Run a quick backtest
        symbol = "BTC/USDT:USDT"
        start_date = "2024-01-01"
        end_date = "2024-02-01"
        
        print(f"📊 Backtesting {symbol} from {start_date} to {end_date}...")
        
        results = await backtest_engine.run_backtest(symbol, start_date, end_date)
        
        if 'error' not in results:
            # Display key results
            summary = results['backtest_summary']
            trades = results['trade_statistics']
            
            print(f"\n✅ Backtest Results:")
            print(f"   💰 Total Return: {summary['total_return_percentage']:.2f}%")
            print(f"   📊 Total Trades: {trades['total_trades']}")
            print(f"   🎯 Win Rate: {trades['win_rate']:.1%}")
            print(f"   📈 Profit Factor: {trades['profit_factor']:.2f}")
            print(f"   ⚠️ Max Drawdown: {results['risk_metrics']['max_drawdown_percentage']:.2f}%")
        else:
            print(f"❌ Backtest failed: {results['error']}")
    
    except Exception as e:
        print(f"❌ Error in backtesting demo: {e}")

async def demo_data_collection():
    """Demonstrate data collection capabilities"""
    print("\n📡 Running Data Collection Demo...")
    
    try:
        collector = DataCollector()
        
        # Collect real-time data
        symbol = "BTC/USDT:USDT"
        print(f"📊 Collecting real-time data for {symbol}...")
        
        market_data = await collector.collect_real_time_data(symbol)
        
        if market_data:
            print(f"\n💰 Current Price: ${market_data['price']:,.2f}")
            print(f"📊 24h Change: {market_data['change_24h']:+.2f}%")
            print(f"📈 Volume: {market_data['volume']:,.0f}")
            print(f"💱 Spread: ${market_data['spread']:.2f}")
            print(f"⚡ Funding Rate: {market_data['funding_rate']:.4%}")
        
        # Collect historical data
        print(f"\n📈 Collecting historical data...")
        historical_data = await collector.collect_historical_data(symbol, '1h', limit=100)
        
        if not historical_data.empty:
            print(f"✅ Collected {len(historical_data)} historical records")
            print(f"📊 Date Range: {historical_data.index[0]} to {historical_data.index[-1]}")
        
        # Get data summary
        summary = collector.get_data_summary()
        print(f"\n📋 Data Summary:")
        print(f"   Symbols: {summary['symbols']}")
        print(f"   Timeframes: {summary['timeframes']}")
        print(f"   Cached Datasets: {len(summary['cached_datasets'])}")
        
    except Exception as e:
        print(f"❌ Error in data collection demo: {e}")

def check_configuration():
    """Check system configuration"""
    print("🔧 Checking System Configuration...")
    
    # Check API keys
    if Config.BITGET_API_KEY:
        print("✅ BitGet API Key configured")
    else:
        print("❌ BitGet API Key not configured")
    
    # Check other settings
    print(f"📊 Default Symbol: {Config.DEFAULT_SYMBOL}")
    print(f"⚠️ Risk Per Trade: {Config.RISK_PER_TRADE:.1%}")
    print(f"🎯 Max Leverage: {Config.MAX_LEVERAGE}")
    print(f"🔄 Sandbox Mode: {Config.BITGET_SANDBOX}")
    
    # Check dependencies
    try:
        import pandas, numpy, sklearn, tensorflow, ccxt, streamlit
        print("✅ All required packages installed")
    except ImportError as e:
        print(f"❌ Missing package: {e}")

async def main():
    """Main demo function"""
    print("🤖 BitGet AI Trading System - Quick Start Demo")
    print("=" * 60)
    
    # Check configuration
    check_configuration()
    
    print("\n" + "=" * 60)
    
    # Run demos
    demos = [
        ("Data Collection", demo_data_collection),
        ("Market Analysis", demo_market_analysis),
        ("Backtesting", demo_backtesting)
    ]
    
    for demo_name, demo_func in demos:
        try:
            print(f"\n🚀 Starting {demo_name} Demo...")
            await demo_func()
            print(f"✅ {demo_name} Demo completed!")
        except Exception as e:
            print(f"❌ {demo_name} Demo failed: {e}")
        
        print("\n" + "-" * 40)
    
    print("\n🎉 Quick Start Demo completed!")
    print("\n📋 Next Steps:")
    print("1. Configure your API keys in .env file")
    print("2. Start with sandbox mode")
    print("3. Run: python main.py --mode analyze")
    print("4. Launch dashboard: python run_dashboard.py")
    print("5. Start live trading: python main.py --mode live")

if __name__ == "__main__":
    asyncio.run(main())