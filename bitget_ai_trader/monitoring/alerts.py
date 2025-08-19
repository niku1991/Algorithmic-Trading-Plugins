import asyncio
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
import json
import requests
from telegram import Bot
from telegram.error import TelegramError
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from config.settings import Config

logger = logging.getLogger(__name__)

class AlertSystem:
    def __init__(self):
        self.telegram_bot = None
        self.chat_id = Config.TELEGRAM_CHAT_ID
        
        if Config.TELEGRAM_BOT_TOKEN:
            try:
                self.telegram_bot = Bot(token=Config.TELEGRAM_BOT_TOKEN)
            except Exception as e:
                logger.error(f"Failed to initialize Telegram bot: {e}")
        
        self.alert_history = []
        self.alert_cooldowns = {}  # Prevent spam
        
    async def send_telegram_alert(self, message: str, priority: str = 'INFO') -> bool:
        """Send alert via Telegram"""
        try:
            if not self.telegram_bot or not self.chat_id:
                return False
            
            # Add priority emoji
            priority_emojis = {
                'CRITICAL': '🚨',
                'HIGH': '⚠️',
                'MEDIUM': '📊',
                'INFO': 'ℹ️'
            }
            
            formatted_message = f"{priority_emojis.get(priority, 'ℹ️')} {message}"
            
            await self.telegram_bot.send_message(
                chat_id=self.chat_id,
                text=formatted_message,
                parse_mode='HTML'
            )
            
            return True
            
        except TelegramError as e:
            logger.error(f"Telegram error: {e}")
            return False
        except Exception as e:
            logger.error(f"Error sending Telegram alert: {e}")
            return False
    
    async def send_trade_alert(self, trade_details: Dict[str, Any]):
        """Send trade execution alert"""
        try:
            symbol = trade_details.get('symbol', 'Unknown')
            side = trade_details.get('side', 'Unknown').upper()
            size = trade_details.get('size', 0)
            price = trade_details.get('entry_price', 0)
            confidence = trade_details.get('confidence', 0)
            
            message = f"""
<b>🎯 TRADE EXECUTED</b>
Symbol: {symbol}
Side: {side}
Size: {size:.4f}
Price: ${price:.2f}
Confidence: {confidence:.1%}
Time: {datetime.now().strftime('%H:%M:%S')}
            """.strip()
            
            await self.send_telegram_alert(message, 'MEDIUM')
            
        except Exception as e:
            logger.error(f"Error sending trade alert: {e}")
    
    async def send_position_alert(self, position_details: Dict[str, Any], alert_type: str):
        """Send position management alert"""
        try:
            symbol = position_details.get('symbol', 'Unknown')
            pnl = position_details.get('pnl', 0)
            pnl_percentage = position_details.get('pnl_percentage', 0)
            reason = position_details.get('reason', 'Unknown')
            
            if alert_type == 'CLOSE':
                emoji = '✅' if pnl > 0 else '❌'
                message = f"""
<b>{emoji} POSITION CLOSED</b>
Symbol: {symbol}
PnL: ${pnl:.2f} ({pnl_percentage:+.2f}%)
Reason: {reason}
Time: {datetime.now().strftime('%H:%M:%S')}
                """.strip()
                
                priority = 'HIGH' if abs(pnl_percentage) > 5 else 'MEDIUM'
                
            elif alert_type == 'STOP_LOSS':
                message = f"""
<b>🛑 STOP LOSS UPDATED</b>
Symbol: {symbol}
New Stop: ${position_details.get('new_stop_loss', 0):.2f}
Reason: {reason}
                """.strip()
                priority = 'MEDIUM'
            
            await self.send_telegram_alert(message, priority)
            
        except Exception as e:
            logger.error(f"Error sending position alert: {e}")
    
    async def send_risk_alert(self, risk_data: Dict[str, Any]):
        """Send risk management alert"""
        try:
            alert_type = risk_data.get('alert_type', 'UNKNOWN')
            
            if alert_type == 'DRAWDOWN':
                drawdown = risk_data.get('drawdown_percentage', 0)
                message = f"""
<b>⚠️ DRAWDOWN ALERT</b>
Current Drawdown: {drawdown:.2f}%
Account Balance: ${risk_data.get('balance', 0):,.2f}
Action: {risk_data.get('action', 'Monitor')}
                """.strip()
                priority = 'HIGH'
                
            elif alert_type == 'DAILY_LIMIT':
                message = f"""
<b>🚫 DAILY LIMIT REACHED</b>
Daily Trades: {risk_data.get('daily_trades', 0)}
Daily PnL: ${risk_data.get('daily_pnl', 0):.2f}
Trading Paused
                """.strip()
                priority = 'HIGH'
                
            elif alert_type == 'EMERGENCY_STOP':
                message = f"""
<b>🚨 EMERGENCY STOP ACTIVATED</b>
Conditions: {', '.join(risk_data.get('conditions', []))}
All positions will be closed
                """.strip()
                priority = 'CRITICAL'
            
            await self.send_telegram_alert(message, priority)
            
        except Exception as e:
            logger.error(f"Error sending risk alert: {e}")
    
    async def send_performance_summary(self, performance_data: Dict[str, Any]):
        """Send daily/session performance summary"""
        try:
            trades_today = performance_data.get('trades_today', 0)
            pnl_today = performance_data.get('pnl_today', 0)
            win_rate = performance_data.get('win_rate', 0)
            balance = performance_data.get('balance', 0)
            
            message = f"""
<b>📊 DAILY PERFORMANCE SUMMARY</b>
Date: {datetime.now().strftime('%Y-%m-%d')}

Trades Today: {trades_today}
PnL Today: ${pnl_today:+.2f}
Win Rate: {win_rate:.1%}
Current Balance: ${balance:,.2f}

Active Positions: {performance_data.get('active_positions', 0)}
            """.strip()
            
            priority = 'HIGH' if pnl_today < -100 else 'INFO'
            await self.send_telegram_alert(message, priority)
            
        except Exception as e:
            logger.error(f"Error sending performance summary: {e}")
    
    async def send_market_alert(self, market_data: Dict[str, Any]):
        """Send market condition alerts"""
        try:
            symbol = market_data.get('symbol', 'Unknown')
            condition = market_data.get('condition', 'Unknown')
            
            if condition == 'HIGH_VOLATILITY':
                message = f"""
<b>⚡ HIGH VOLATILITY DETECTED</b>
Symbol: {symbol}
Volatility: {market_data.get('volatility', 0):.2%}
Opportunity Score: {market_data.get('opportunity_score', 0):.0f}/100
                """.strip()
                priority = 'MEDIUM'
                
            elif condition == 'TREND_CHANGE':
                message = f"""
<b>🔄 TREND CHANGE DETECTED</b>
Symbol: {symbol}
New Trend: {market_data.get('new_trend', 'Unknown')}
Confidence: {market_data.get('confidence', 0):.1%}
                """.strip()
                priority = 'MEDIUM'
            
            elif condition == 'BREAKOUT':
                message = f"""
<b>💥 BREAKOUT DETECTED</b>
Symbol: {symbol}
Direction: {market_data.get('direction', 'Unknown')}
Price: ${market_data.get('price', 0):.2f}
Volume Spike: {market_data.get('volume_spike', False)}
                """.strip()
                priority = 'HIGH'
            
            # Check cooldown to prevent spam
            cooldown_key = f"{symbol}_{condition}"
            if self._check_alert_cooldown(cooldown_key, minutes=15):
                await self.send_telegram_alert(message, priority)
            
        except Exception as e:
            logger.error(f"Error sending market alert: {e}")
    
    def _check_alert_cooldown(self, alert_key: str, minutes: int = 15) -> bool:
        """Check if alert is not in cooldown period"""
        now = datetime.now()
        
        if alert_key in self.alert_cooldowns:
            last_sent = self.alert_cooldowns[alert_key]
            if now - last_sent < timedelta(minutes=minutes):
                return False
        
        self.alert_cooldowns[alert_key] = now
        return True
    
    async def send_system_alert(self, alert_type: str, details: Dict[str, Any]):
        """Send system-level alerts"""
        try:
            if alert_type == 'STARTUP':
                message = f"""
<b>🚀 AI TRADING SYSTEM STARTED</b>
Balance: ${details.get('balance', 0):,.2f}
Symbols: {details.get('symbols', 0)}
Models Loaded: {details.get('models_loaded', False)}
Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
                """.strip()
                priority = 'INFO'
                
            elif alert_type == 'SHUTDOWN':
                message = f"""
<b>🛑 AI TRADING SYSTEM STOPPED</b>
Final Balance: ${details.get('final_balance', 0):,.2f}
Total Trades: {details.get('total_trades', 0)}
Session PnL: ${details.get('session_pnl', 0):+.2f}
Duration: {details.get('duration', 'Unknown')}
                """.strip()
                priority = 'INFO'
                
            elif alert_type == 'ERROR':
                message = f"""
<b>❌ SYSTEM ERROR</b>
Error: {details.get('error', 'Unknown error')}
Component: {details.get('component', 'Unknown')}
Time: {datetime.now().strftime('%H:%M:%S')}
                """.strip()
                priority = 'HIGH'
            
            await self.send_telegram_alert(message, priority)
            
        except Exception as e:
            logger.error(f"Error sending system alert: {e}")
    
    def record_alert(self, alert_type: str, message: str, priority: str):
        """Record alert in history"""
        try:
            alert_record = {
                'timestamp': datetime.now().isoformat(),
                'type': alert_type,
                'message': message,
                'priority': priority
            }
            
            self.alert_history.append(alert_record)
            
            # Keep only last 1000 alerts
            if len(self.alert_history) > 1000:
                self.alert_history = self.alert_history[-1000:]
                
        except Exception as e:
            logger.error(f"Error recording alert: {e}")
    
    def get_alert_summary(self) -> Dict[str, Any]:
        """Get summary of recent alerts"""
        try:
            if not self.alert_history:
                return {'total_alerts': 0}
            
            recent_alerts = [
                alert for alert in self.alert_history
                if datetime.fromisoformat(alert['timestamp']) > datetime.now() - timedelta(hours=24)
            ]
            
            priority_counts = {}
            for alert in recent_alerts:
                priority = alert['priority']
                priority_counts[priority] = priority_counts.get(priority, 0) + 1
            
            return {
                'total_alerts': len(self.alert_history),
                'recent_alerts_24h': len(recent_alerts),
                'priority_breakdown': priority_counts,
                'latest_alerts': self.alert_history[-10:]  # Last 10 alerts
            }
            
        except Exception as e:
            logger.error(f"Error getting alert summary: {e}")
            return {'total_alerts': 0}

class PerformanceMonitor:
    def __init__(self, alert_system: AlertSystem):
        self.alert_system = alert_system
        self.performance_history = []
        self.monitoring_active = False
        
    async def monitor_trading_performance(self, trading_engine):
        """Continuously monitor trading performance"""
        try:
            self.monitoring_active = True
            logger.info("Performance monitoring started")
            
            while self.monitoring_active:
                try:
                    # Get current status
                    status = trading_engine.get_status()
                    
                    # Record performance snapshot
                    performance_snapshot = {
                        'timestamp': datetime.now().isoformat(),
                        'balance': status['account_balance'],
                        'pnl': status['total_pnl'],
                        'trades': status['trades_executed'],
                        'positions': status['active_positions'],
                        'is_running': status['is_running']
                    }
                    
                    self.performance_history.append(performance_snapshot)
                    
                    # Check for performance alerts
                    await self._check_performance_alerts(status)
                    
                    # Send hourly summary
                    if datetime.now().minute == 0:
                        await self._send_hourly_summary(status)
                    
                    await asyncio.sleep(300)  # Check every 5 minutes
                    
                except Exception as e:
                    logger.error(f"Error in performance monitoring: {e}")
                    await asyncio.sleep(60)
            
        except Exception as e:
            logger.error(f"Error starting performance monitor: {e}")
    
    async def _check_performance_alerts(self, status: Dict[str, Any]):
        """Check for performance-based alerts"""
        try:
            risk_metrics = status.get('risk_metrics', {})
            
            # Check win rate alert
            win_rate = risk_metrics.get('win_rate', 0)
            if win_rate < 0.3 and status['trades_executed'] > 10:
                await self.alert_system.send_risk_alert({
                    'alert_type': 'LOW_WIN_RATE',
                    'win_rate': win_rate,
                    'trades': status['trades_executed']
                })
            
            # Check daily loss alert
            daily_pnl = risk_metrics.get('daily_pnl_today', 0)
            if daily_pnl < -status['account_balance'] * 0.05:  # 5% daily loss
                await self.alert_system.send_risk_alert({
                    'alert_type': 'DAILY_LIMIT',
                    'daily_pnl': daily_pnl,
                    'daily_trades': risk_metrics.get('daily_trades_today', 0)
                })
            
            # Check drawdown alert
            max_drawdown = risk_metrics.get('max_drawdown', 0)
            if abs(max_drawdown) > 0.1:  # 10% drawdown
                await self.alert_system.send_risk_alert({
                    'alert_type': 'DRAWDOWN',
                    'drawdown_percentage': abs(max_drawdown) * 100,
                    'balance': status['account_balance'],
                    'action': 'Review Strategy'
                })
            
        except Exception as e:
            logger.error(f"Error checking performance alerts: {e}")
    
    async def _send_hourly_summary(self, status: Dict[str, Any]):
        """Send hourly performance summary"""
        try:
            await self.alert_system.send_performance_summary({
                'trades_today': status.get('trades_executed', 0),
                'pnl_today': status.get('total_pnl', 0),
                'win_rate': status.get('risk_metrics', {}).get('win_rate', 0),
                'balance': status.get('account_balance', 0),
                'active_positions': status.get('active_positions', 0)
            })
            
        except Exception as e:
            logger.error(f"Error sending hourly summary: {e}")
    
    def stop_monitoring(self):
        """Stop performance monitoring"""
        self.monitoring_active = False
        logger.info("Performance monitoring stopped")
    
    def get_performance_metrics(self) -> Dict[str, Any]:
        """Get comprehensive performance metrics"""
        try:
            if not self.performance_history:
                return {}
            
            df = pd.DataFrame(self.performance_history)
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            
            # Calculate metrics
            latest = df.iloc[-1]
            first = df.iloc[0]
            
            total_return = (latest['balance'] - first['balance']) / first['balance']
            
            # Calculate daily returns
            df['daily_return'] = df['balance'].pct_change().fillna(0)
            sharpe_ratio = df['daily_return'].mean() / df['daily_return'].std() * np.sqrt(365) if df['daily_return'].std() > 0 else 0
            
            # Maximum drawdown
            df['cumulative_return'] = (1 + df['daily_return']).cumprod()
            df['running_max'] = df['cumulative_return'].expanding().max()
            df['drawdown'] = (df['cumulative_return'] - df['running_max']) / df['running_max']
            max_drawdown = df['drawdown'].min()
            
            return {
                'monitoring_duration_hours': (latest['timestamp'] - first['timestamp']).total_seconds() / 3600,
                'total_return_percentage': total_return * 100,
                'current_balance': latest['balance'],
                'total_trades': latest['trades'],
                'current_positions': latest['positions'],
                'sharpe_ratio': sharpe_ratio,
                'max_drawdown_percentage': max_drawdown * 100,
                'volatility_annualized': df['daily_return'].std() * np.sqrt(365),
                'data_points': len(df)
            }
            
        except Exception as e:
            logger.error(f"Error calculating performance metrics: {e}")
            return {}

class MarketConditionMonitor:
    def __init__(self, alert_system: AlertSystem):
        self.alert_system = alert_system
        self.monitoring_active = False
        self.last_conditions = {}
        
    async def monitor_market_conditions(self, data_collector):
        """Monitor market conditions for significant changes"""
        try:
            self.monitoring_active = True
            logger.info("Market condition monitoring started")
            
            while self.monitoring_active:
                try:
                    # Get market sentiment data
                    sentiment_data = await data_collector.collect_market_sentiment_data()
                    
                    # Check for significant changes
                    await self._check_market_alerts(sentiment_data)
                    
                    await asyncio.sleep(300)  # Check every 5 minutes
                    
                except Exception as e:
                    logger.error(f"Error in market monitoring: {e}")
                    await asyncio.sleep(60)
            
        except Exception as e:
            logger.error(f"Error starting market monitor: {e}")
    
    async def _check_market_alerts(self, sentiment_data: Dict[str, Any]):
        """Check for market condition alerts"""
        try:
            for symbol, data in sentiment_data.items():
                # Check for high volatility
                if abs(data.get('price_change_24h', 0)) > 10:  # 10% daily change
                    await self.alert_system.send_market_alert({
                        'symbol': symbol,
                        'condition': 'HIGH_VOLATILITY',
                        'volatility': abs(data.get('price_change_24h', 0)),
                        'opportunity_score': 75
                    })
                
                # Check for unusual funding rates
                funding_rate = data.get('funding_rate', 0)
                if abs(funding_rate) > 0.01:  # 1% funding rate
                    await self.alert_system.send_market_alert({
                        'symbol': symbol,
                        'condition': 'EXTREME_FUNDING',
                        'funding_rate': funding_rate,
                        'direction': 'Long Squeeze' if funding_rate > 0 else 'Short Squeeze'
                    })
                
                # Check for volume spikes
                volume_ratio = data.get('bid_ask_ratio', 1)
                if volume_ratio > 3 or volume_ratio < 0.33:  # Imbalanced order book
                    await self.alert_system.send_market_alert({
                        'symbol': symbol,
                        'condition': 'ORDER_BOOK_IMBALANCE',
                        'ratio': volume_ratio,
                        'bias': 'Bullish' if volume_ratio > 3 else 'Bearish'
                    })
            
        except Exception as e:
            logger.error(f"Error checking market alerts: {e}")
    
    def stop_monitoring(self):
        """Stop market condition monitoring"""
        self.monitoring_active = False
        logger.info("Market condition monitoring stopped")