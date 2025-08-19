#!/usr/bin/env python3
"""
BitGet AI Trading System - Demo Mode
====================================

This demo shows the AI trading system capabilities without requiring
actual API keys or live trading.
"""

import asyncio
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class DemoTradingSystem:
    def __init__(self):
        self.balance = 10000.0
        self.trades = []
        self.positions = []
        
    def generate_demo_data(self, symbol: str = "BTC/USDT", days: int = 30) -> pd.DataFrame:
        """Generate realistic demo market data"""
        logger.info(f"Generating {days} days of demo data for {symbol}...")
        
        # Create time series
        end_time = datetime.now()
        start_time = end_time - timedelta(days=days)
        dates = pd.date_range(start=start_time, end=end_time, freq='1H')
        
        # Generate realistic price data using geometric Brownian motion
        np.random.seed(42)
        
        # Parameters for BTC-like behavior
        initial_price = 50000
        drift = 0.0001  # Slight upward drift
        volatility = 0.02  # 2% hourly volatility
        
        # Generate price path
        returns = np.random.normal(drift, volatility, len(dates))
        prices = [initial_price]
        
        for i in range(1, len(dates)):
            price = prices[-1] * (1 + returns[i])
            prices.append(max(price, 1000))  # Minimum price floor
        
        # Create OHLCV data
        df = pd.DataFrame(index=dates)
        df['close'] = prices
        
        # Generate OHLC from close prices
        df['open'] = df['close'].shift(1).fillna(df['close'])
        
        # Add some randomness to high/low
        noise_high = np.random.uniform(0.001, 0.005, len(df))
        noise_low = np.random.uniform(0.001, 0.005, len(df))
        
        df['high'] = df[['open', 'close']].max(axis=1) * (1 + noise_high)
        df['low'] = df[['open', 'close']].min(axis=1) * (1 - noise_low)
        
        # Generate volume (higher volume during price movements)
        price_change = abs(df['close'].pct_change())
        base_volume = np.random.uniform(100, 500, len(df))
        volume_multiplier = 1 + (price_change * 10)  # Higher volume on big moves
        df['volume'] = base_volume * volume_multiplier
        
        return df.dropna()
    
    def calculate_technical_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """Calculate basic technical indicators for demo"""
        logger.info("Calculating technical indicators...")
        
        df = df.copy()
        
        # Simple moving averages
        df['sma_20'] = df['close'].rolling(20).mean()
        df['sma_50'] = df['close'].rolling(50).mean()
        
        # RSI
        delta = df['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(14).mean()
        rs = gain / loss
        df['rsi'] = 100 - (100 / (1 + rs))
        
        # MACD
        ema_12 = df['close'].ewm(span=12).mean()
        ema_26 = df['close'].ewm(span=26).mean()
        df['macd'] = ema_12 - ema_26
        df['macd_signal'] = df['macd'].ewm(span=9).mean()
        
        # Bollinger Bands
        df['bb_middle'] = df['close'].rolling(20).mean()
        bb_std = df['close'].rolling(20).std()
        df['bb_upper'] = df['bb_middle'] + (bb_std * 2)
        df['bb_lower'] = df['bb_middle'] - (bb_std * 2)
        
        # Volume indicators
        df['volume_sma'] = df['volume'].rolling(20).mean()
        df['volume_ratio'] = df['volume'] / df['volume_sma']
        
        return df.dropna()
    
    def generate_ai_signals(self, df: pd.DataFrame) -> pd.DataFrame:
        """Generate AI trading signals for demo"""
        logger.info("Generating AI trading signals...")
        
        df = df.copy()
        
        # Simulate AI predictions based on technical indicators
        signals = []
        confidences = []
        
        for i in range(len(df)):
            # Multi-factor signal generation
            signal_score = 0
            
            # RSI signals
            if df['rsi'].iloc[i] < 30:  # Oversold
                signal_score += 1
            elif df['rsi'].iloc[i] > 70:  # Overbought
                signal_score -= 1
            
            # MACD signals
            if df['macd'].iloc[i] > df['macd_signal'].iloc[i]:
                signal_score += 0.5
            else:
                signal_score -= 0.5
            
            # Moving average signals
            if df['close'].iloc[i] > df['sma_20'].iloc[i]:
                signal_score += 0.5
            else:
                signal_score -= 0.5
            
            # Bollinger band signals
            bb_position = (df['close'].iloc[i] - df['bb_lower'].iloc[i]) / (df['bb_upper'].iloc[i] - df['bb_lower'].iloc[i])
            if bb_position < 0.2:  # Near lower band
                signal_score += 0.5
            elif bb_position > 0.8:  # Near upper band
                signal_score -= 0.5
            
            # Volume confirmation
            if df['volume_ratio'].iloc[i] > 1.5:  # High volume
                signal_score *= 1.2
            
            # Determine signal
            if signal_score > 1:
                signal = 'BUY'
                confidence = min(0.95, 0.6 + abs(signal_score) * 0.1)
            elif signal_score < -1:
                signal = 'SELL'
                confidence = min(0.95, 0.6 + abs(signal_score) * 0.1)
            else:
                signal = 'HOLD'
                confidence = 0.5
            
            signals.append(signal)
            confidences.append(confidence)
        
        df['ai_signal'] = signals
        df['ai_confidence'] = confidences
        
        return df
    
    def simulate_trading(self, df: pd.DataFrame) -> dict:
        """Simulate trading based on AI signals"""
        logger.info("Simulating trading execution...")
        
        position = None
        trades = []
        balance_history = [self.balance]
        
        for i in range(len(df)):
            current_price = df['close'].iloc[i]
            signal = df['ai_signal'].iloc[i]
            confidence = df['ai_confidence'].iloc[i]
            timestamp = df.index[i]
            
            # Close existing position if conditions met
            if position:
                # Calculate current PnL
                if position['side'] == 'BUY':
                    pnl_pct = (current_price - position['entry_price']) / position['entry_price']
                else:
                    pnl_pct = (position['entry_price'] - current_price) / position['entry_price']
                
                should_close = False
                close_reason = ""
                
                # Stop loss (-2%)
                if pnl_pct < -0.02:
                    should_close = True
                    close_reason = "Stop Loss"
                
                # Take profit (+4%)
                elif pnl_pct > 0.04:
                    should_close = True
                    close_reason = "Take Profit"
                
                # Signal reversal
                elif (position['side'] == 'BUY' and signal == 'SELL' and confidence > 0.7) or \
                     (position['side'] == 'SELL' and signal == 'BUY' and confidence > 0.7):
                    should_close = True
                    close_reason = "Signal Reversal"
                
                # Time exit (max 24 hours)
                elif (timestamp - position['entry_time']).total_seconds() > 86400:
                    should_close = True
                    close_reason = "Time Exit"
                
                if should_close:
                    # Close position
                    pnl_amount = position['size'] * position['entry_price'] * pnl_pct
                    self.balance += pnl_amount
                    
                    trade = {
                        'entry_time': position['entry_time'],
                        'exit_time': timestamp,
                        'symbol': 'BTC/USDT',
                        'side': position['side'],
                        'entry_price': position['entry_price'],
                        'exit_price': current_price,
                        'size': position['size'],
                        'pnl': pnl_amount,
                        'pnl_percentage': pnl_pct * 100,
                        'confidence': position['confidence'],
                        'close_reason': close_reason
                    }
                    
                    trades.append(trade)
                    position = None
            
            # Open new position if signal is strong enough
            if not position and signal in ['BUY', 'SELL'] and confidence > 0.7:
                # Position sizing (2% risk)
                risk_amount = self.balance * 0.02
                position_size = risk_amount / (current_price * 0.02)  # 2% stop loss
                
                position = {
                    'entry_time': timestamp,
                    'side': signal,
                    'entry_price': current_price,
                    'size': position_size,
                    'confidence': confidence
                }
            
            balance_history.append(self.balance)
        
        # Close final position if exists
        if position:
            final_price = df['close'].iloc[-1]
            if position['side'] == 'BUY':
                pnl_pct = (final_price - position['entry_price']) / position['entry_price']
            else:
                pnl_pct = (position['entry_price'] - final_price) / position['entry_price']
            
            pnl_amount = position['size'] * position['entry_price'] * pnl_pct
            self.balance += pnl_amount
            
            trade = {
                'entry_time': position['entry_time'],
                'exit_time': df.index[-1],
                'symbol': 'BTC/USDT',
                'side': position['side'],
                'entry_price': position['entry_price'],
                'exit_price': final_price,
                'size': position['size'],
                'pnl': pnl_amount,
                'pnl_percentage': pnl_pct * 100,
                'confidence': position['confidence'],
                'close_reason': 'Demo End'
            }
            
            trades.append(trade)
        
        return {
            'trades': trades,
            'balance_history': balance_history,
            'final_balance': self.balance
        }
    
    def analyze_performance(self, results: dict) -> dict:
        """Analyze trading performance"""
        trades = results['trades']
        
        if not trades:
            return {'error': 'No trades executed'}
        
        trades_df = pd.DataFrame(trades)
        
        # Basic statistics
        total_trades = len(trades_df)
        winning_trades = len(trades_df[trades_df['pnl'] > 0])
        losing_trades = len(trades_df[trades_df['pnl'] < 0])
        
        win_rate = winning_trades / total_trades if total_trades > 0 else 0
        
        total_pnl = trades_df['pnl'].sum()
        avg_win = trades_df[trades_df['pnl'] > 0]['pnl'].mean() if winning_trades > 0 else 0
        avg_loss = trades_df[trades_df['pnl'] < 0]['pnl'].mean() if losing_trades > 0 else 0
        
        # Profit factor
        total_wins = trades_df[trades_df['pnl'] > 0]['pnl'].sum()
        total_losses = abs(trades_df[trades_df['pnl'] < 0]['pnl'].sum())
        profit_factor = total_wins / total_losses if total_losses > 0 else float('inf')
        
        # Returns
        initial_balance = 10000
        final_balance = results['final_balance']
        total_return = (final_balance - initial_balance) / initial_balance * 100
        
        return {
            'total_trades': total_trades,
            'win_rate': win_rate,
            'total_pnl': total_pnl,
            'total_return_pct': total_return,
            'profit_factor': profit_factor,
            'avg_win': avg_win,
            'avg_loss': avg_loss,
            'largest_win': trades_df['pnl'].max(),
            'largest_loss': trades_df['pnl'].min(),
            'final_balance': final_balance
        }
    
    def print_results(self, performance: dict):
        """Print formatted results"""
        print("\n" + "="*60)
        print("🤖 BITGET AI TRADING SYSTEM - DEMO RESULTS")
        print("="*60)
        
        print(f"\n💰 FINANCIAL PERFORMANCE:")
        print(f"   Initial Balance:    ${10000:,.2f}")
        print(f"   Final Balance:      ${performance['final_balance']:,.2f}")
        print(f"   Total PnL:          ${performance['total_pnl']:+,.2f}")
        print(f"   Total Return:       {performance['total_return_pct']:+.2f}%")
        
        print(f"\n📊 TRADING STATISTICS:")
        print(f"   Total Trades:       {performance['total_trades']}")
        print(f"   Win Rate:           {performance['win_rate']:.1%}")
        print(f"   Profit Factor:      {performance['profit_factor']:.2f}")
        
        print(f"\n🎯 TRADE ANALYSIS:")
        print(f"   Average Win:        ${performance['avg_win']:+.2f}")
        print(f"   Average Loss:       ${performance['avg_loss']:+.2f}")
        print(f"   Largest Win:        ${performance['largest_win']:+.2f}")
        print(f"   Largest Loss:       ${performance['largest_loss']:+.2f}")
        
        # Performance rating
        score = 0
        if performance['win_rate'] > 0.6:
            score += 25
        if performance['profit_factor'] > 1.5:
            score += 25
        if performance['total_return_pct'] > 10:
            score += 25
        if performance['total_return_pct'] > 0:
            score += 25
        
        if score >= 75:
            rating = "🌟 EXCELLENT"
        elif score >= 50:
            rating = "👍 GOOD"
        elif score >= 25:
            rating = "⚠️ FAIR"
        else:
            rating = "❌ POOR"
        
        print(f"\n🏆 PERFORMANCE RATING: {rating} ({score}/100)")
        
        print(f"\n💡 KEY INSIGHTS:")
        if performance['win_rate'] > 0.6:
            print("   ✅ High win rate indicates good signal quality")
        if performance['profit_factor'] > 1.5:
            print("   ✅ Strong profit factor shows good risk management")
        if performance['total_return_pct'] > 15:
            print("   ✅ Excellent returns for the demo period")
        
        print(f"\n⚠️ IMPORTANT NOTES:")
        print("   • This is a demonstration with simulated data")
        print("   • Real trading involves additional risks and costs")
        print("   • Always test with small amounts first")
        print("   • Past performance doesn't guarantee future results")

async def main():
    """Run the demo"""
    print("🚀 Starting BitGet AI Trading System Demo...")
    print("This demo will show you how the AI system analyzes and trades crypto markets.")
    
    # Initialize demo system
    demo = DemoTradingSystem()
    
    try:
        # Generate demo data
        df = demo.generate_demo_data("BTC/USDT", days=30)
        print(f"✅ Generated {len(df)} hours of market data")
        
        # Calculate technical indicators
        df = demo.calculate_technical_indicators(df)
        print(f"✅ Calculated technical indicators")
        
        # Generate AI signals
        df = demo.generate_ai_signals(df)
        print(f"✅ Generated AI trading signals")
        
        # Simulate trading
        results = demo.simulate_trading(df)
        print(f"✅ Simulated trading execution")
        
        # Analyze performance
        performance = demo.analyze_performance(results)
        
        # Print results
        demo.print_results(performance)
        
        # Save demo results
        demo_data = {
            'performance': performance,
            'trades': results['trades'],
            'demo_timestamp': datetime.now().isoformat()
        }
        
        with open('demo_results.json', 'w') as f:
            json.dump(demo_data, f, indent=2, default=str)
        
        print(f"\n💾 Demo results saved to 'demo_results.json'")
        
        print(f"\n🚀 NEXT STEPS:")
        print("1. 📝 Configure your BitGet API keys in .env file")
        print("2. 🧪 Test in sandbox mode first")
        print("3. 📊 Run backtests on historical data")
        print("4. 🌐 Launch the web dashboard: python run_dashboard.py")
        print("5. 🤖 Start live trading: python main.py --mode live")
        
    except Exception as e:
        logger.error(f"Demo failed: {e}")
        print(f"❌ Demo failed: {e}")

if __name__ == "__main__":
    asyncio.run(main())