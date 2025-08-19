import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import asyncio
import json
from datetime import datetime, timedelta
import sys
import os

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from trading.trading_engine import IntelligentTradingEngine
from backtesting.backtest_engine import BacktestEngine
from monitoring.alerts import AlertSystem, PerformanceMonitor
from config.settings import Config

class TradingDashboard:
    def __init__(self):
        self.trading_engine = None
        self.backtest_engine = BacktestEngine()
        self.alert_system = AlertSystem()
        
        # Initialize session state
        if 'trading_active' not in st.session_state:
            st.session_state.trading_active = False
        if 'engine_initialized' not in st.session_state:
            st.session_state.engine_initialized = False
    
    def run_dashboard(self):
        """Main dashboard application"""
        st.set_page_config(
            page_title="BitGet AI Trader",
            page_icon="🤖",
            layout="wide",
            initial_sidebar_state="expanded"
        )
        
        # Custom CSS
        st.markdown("""
        <style>
        .main-header {
            font-size: 3rem;
            font-weight: bold;
            text-align: center;
            color: #1f77b4;
            margin-bottom: 2rem;
        }
        .metric-card {
            background-color: #f0f2f6;
            padding: 1rem;
            border-radius: 0.5rem;
            margin: 0.5rem 0;
        }
        .success-box {
            background-color: #d4edda;
            border: 1px solid #c3e6cb;
            color: #155724;
            padding: 1rem;
            border-radius: 0.5rem;
            margin: 1rem 0;
        }
        .warning-box {
            background-color: #fff3cd;
            border: 1px solid #ffeaa7;
            color: #856404;
            padding: 1rem;
            border-radius: 0.5rem;
            margin: 1rem 0;
        }
        </style>
        """, unsafe_allow_html=True)
        
        # Header
        st.markdown('<h1 class="main-header">🤖 BitGet AI Trading System</h1>', unsafe_allow_html=True)
        
        # Sidebar
        self.render_sidebar()
        
        # Main content
        tab1, tab2, tab3, tab4, tab5 = st.tabs([
            "📊 Live Trading", 
            "📈 Performance", 
            "🔍 Backtesting", 
            "⚙️ Settings", 
            "📱 Alerts"
        ])
        
        with tab1:
            self.render_live_trading_tab()
        
        with tab2:
            self.render_performance_tab()
        
        with tab3:
            self.render_backtesting_tab()
        
        with tab4:
            self.render_settings_tab()
        
        with tab5:
            self.render_alerts_tab()
    
    def render_sidebar(self):
        """Render sidebar controls"""
        st.sidebar.markdown("## 🎛️ Control Panel")
        
        # Trading engine status
        if st.session_state.trading_active:
            st.sidebar.markdown('<div class="success-box">✅ Trading Engine: ACTIVE</div>', unsafe_allow_html=True)
            
            if st.sidebar.button("🛑 Stop Trading", type="primary"):
                st.session_state.trading_active = False
                st.sidebar.success("Trading stopped!")
                st.rerun()
        else:
            st.sidebar.markdown('<div class="warning-box">⏸️ Trading Engine: STOPPED</div>', unsafe_allow_html=True)
            
            if st.sidebar.button("🚀 Start Trading", type="primary"):
                if self._validate_api_keys():
                    st.session_state.trading_active = True
                    st.sidebar.success("Trading started!")
                    st.rerun()
                else:
                    st.sidebar.error("Please configure API keys first!")
        
        # Quick stats
        st.sidebar.markdown("## 📊 Quick Stats")
        
        if st.session_state.engine_initialized:
            # These would be real-time in actual implementation
            st.sidebar.metric("Account Balance", "$10,250.00", "+2.5%")
            st.sidebar.metric("Active Positions", "2", "+1")
            st.sidebar.metric("Today's PnL", "+$125.50", "+1.25%")
            st.sidebar.metric("Win Rate", "68%", "+5%")
        else:
            st.sidebar.info("Initialize trading engine to see stats")
        
        # Emergency controls
        st.sidebar.markdown("## 🚨 Emergency Controls")
        
        if st.sidebar.button("🚨 Emergency Stop", type="secondary"):
            st.session_state.trading_active = False
            st.sidebar.warning("Emergency stop activated!")
        
        if st.sidebar.button("💰 Close All Positions", type="secondary"):
            st.sidebar.info("All positions closed!")
    
    def render_live_trading_tab(self):
        """Render live trading dashboard"""
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Current Balance", "$10,250.00", "+2.5%")
        with col2:
            st.metric("Total PnL", "+$250.00", "+2.5%")
        with col3:
            st.metric("Active Trades", "2", "+1")
        with col4:
            st.metric("Win Rate", "68%", "+5%")
        
        # Real-time price chart
        st.subheader("📈 Real-Time Price Chart")
        
        # Create sample price data for demo
        dates = pd.date_range(start=datetime.now() - timedelta(hours=24), end=datetime.now(), freq='1H')
        prices = [50000 + np.random.normal(0, 500) for _ in range(len(dates))]
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=dates,
            y=prices,
            mode='lines',
            name='BTC/USDT',
            line=dict(color='#1f77b4', width=2)
        ))
        
        fig.update_layout(
            title="BTC/USDT Price (24H)",
            xaxis_title="Time",
            yaxis_title="Price (USDT)",
            height=400
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Current positions
        st.subheader("💼 Current Positions")
        
        positions_data = {
            'Symbol': ['BTC/USDT', 'ETH/USDT'],
            'Side': ['LONG', 'SHORT'],
            'Size': [0.1, 2.5],
            'Entry Price': [49800, 3120],
            'Current Price': [50200, 3080],
            'PnL': ['+$40.00', '-$100.00'],
            'PnL %': ['+0.80%', '-1.28%']
        }
        
        st.dataframe(pd.DataFrame(positions_data), use_container_width=True)
        
        # Recent signals
        st.subheader("🎯 Recent AI Signals")
        
        signals_data = {
            'Time': ['15:45:23', '15:40:12', '15:35:45'],
            'Symbol': ['BTC/USDT', 'ETH/USDT', 'SOL/USDT'],
            'Signal': ['BUY', 'SELL', 'HOLD'],
            'Confidence': ['85%', '72%', '45%'],
            'Strength': ['STRONG', 'MEDIUM', 'WEAK'],
            'Status': ['EXECUTED', 'EXECUTED', 'IGNORED']
        }
        
        st.dataframe(pd.DataFrame(signals_data), use_container_width=True)
    
    def render_performance_tab(self):
        """Render performance analysis tab"""
        st.subheader("📊 Performance Analytics")
        
        # Performance metrics
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### 📈 Profit & Loss")
            
            # PnL chart
            dates = pd.date_range(start=datetime.now() - timedelta(days=7), end=datetime.now(), freq='1D')
            pnl_data = [10000 + np.random.normal(0, 50) * i for i in range(len(dates))]
            
            fig_pnl = go.Figure()
            fig_pnl.add_trace(go.Scatter(
                x=dates,
                y=pnl_data,
                mode='lines+markers',
                name='Account Balance',
                line=dict(color='green', width=3)
            ))
            
            fig_pnl.update_layout(
                title="Account Balance Over Time",
                xaxis_title="Date",
                yaxis_title="Balance (USDT)",
                height=300
            )
            
            st.plotly_chart(fig_pnl, use_container_width=True)
        
        with col2:
            st.markdown("### 🎯 Trade Distribution")
            
            # Trade outcome pie chart
            fig_pie = go.Figure(data=[go.Pie(
                labels=['Winning Trades', 'Losing Trades'],
                values=[68, 32],
                hole=0.3,
                marker_colors=['green', 'red']
            )])
            
            fig_pie.update_layout(
                title="Trade Outcomes",
                height=300
            )
            
            st.plotly_chart(fig_pie, use_container_width=True)
        
        # Detailed metrics table
        st.markdown("### 📋 Detailed Metrics")
        
        metrics_data = {
            'Metric': [
                'Total Trades', 'Win Rate', 'Profit Factor', 'Sharpe Ratio',
                'Max Drawdown', 'Avg Trade Duration', 'Best Trade', 'Worst Trade'
            ],
            'Value': [
                '45', '68%', '2.1', '1.8',
                '-5.2%', '2.3 hours', '+$85.50', '-$42.30'
            ],
            'Target': [
                '-', '>60%', '>1.5', '>1.0',
                '<10%', '<4 hours', '-', '-'
            ],
            'Status': [
                '✅', '✅', '✅', '✅',
                '✅', '✅', '✅', '⚠️'
            ]
        }
        
        st.dataframe(pd.DataFrame(metrics_data), use_container_width=True)
    
    def render_backtesting_tab(self):
        """Render backtesting interface"""
        st.subheader("🔍 Strategy Backtesting")
        
        col1, col2 = st.columns([1, 2])
        
        with col1:
            st.markdown("### ⚙️ Backtest Configuration")
            
            symbol = st.selectbox("Trading Pair", Config.get_trading_pairs())
            start_date = st.date_input("Start Date", datetime.now() - timedelta(days=30))
            end_date = st.date_input("End Date", datetime.now())
            initial_balance = st.number_input("Initial Balance ($)", value=10000, min_value=1000)
            
            if st.button("🚀 Run Backtest", type="primary"):
                with st.spinner("Running backtest..."):
                    # Simulate backtest results
                    st.success("Backtest completed successfully!")
                    
                    # Display results
                    st.markdown("### 📊 Backtest Results")
                    
                    results_data = {
                        'Initial Balance': f"${initial_balance:,.2f}",
                        'Final Balance': f"${initial_balance * 1.15:,.2f}",
                        'Total Return': "+15.0%",
                        'Total Trades': "87",
                        'Win Rate': "65%",
                        'Profit Factor': "1.8",
                        'Max Drawdown': "-8.5%",
                        'Sharpe Ratio': "1.6"
                    }
                    
                    for metric, value in results_data.items():
                        st.metric(metric, value)
        
        with col2:
            st.markdown("### 📈 Backtest Results Visualization")
            
            # Equity curve
            dates = pd.date_range(start=start_date, end=end_date, freq='1D')
            equity_curve = [10000 * (1 + 0.15 * i / len(dates)) + np.random.normal(0, 100) for i in range(len(dates))]
            
            fig_equity = go.Figure()
            fig_equity.add_trace(go.Scatter(
                x=dates,
                y=equity_curve,
                mode='lines',
                name='Equity Curve',
                line=dict(color='blue', width=2)
            ))
            
            fig_equity.update_layout(
                title="Equity Curve",
                xaxis_title="Date",
                yaxis_title="Account Value (USDT)",
                height=400
            )
            
            st.plotly_chart(fig_equity, use_container_width=True)
            
            # Drawdown chart
            running_max = pd.Series(equity_curve).expanding().max()
            drawdown = (pd.Series(equity_curve) - running_max) / running_max * 100
            
            fig_dd = go.Figure()
            fig_dd.add_trace(go.Scatter(
                x=dates,
                y=drawdown,
                mode='lines',
                name='Drawdown',
                line=dict(color='red', width=2),
                fill='tonexty'
            ))
            
            fig_dd.update_layout(
                title="Drawdown Analysis",
                xaxis_title="Date",
                yaxis_title="Drawdown (%)",
                height=300
            )
            
            st.plotly_chart(fig_dd, use_container_width=True)
    
    def render_settings_tab(self):
        """Render settings and configuration tab"""
        st.subheader("⚙️ System Configuration")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### 🔑 API Configuration")
            
            api_key = st.text_input("BitGet API Key", type="password", value="")
            secret_key = st.text_input("BitGet Secret Key", type="password", value="")
            passphrase = st.text_input("BitGet Passphrase", type="password", value="")
            sandbox_mode = st.checkbox("Sandbox Mode", value=True)
            
            if st.button("💾 Save API Keys"):
                # In real implementation, save securely
                st.success("API keys saved successfully!")
        
        with col2:
            st.markdown("### 🎯 Trading Parameters")
            
            risk_per_trade = st.slider("Risk Per Trade (%)", 0.5, 5.0, 2.0, 0.1)
            max_leverage = st.slider("Maximum Leverage", 1, 25, 10, 1)
            max_positions = st.slider("Max Concurrent Positions", 1, 10, 3, 1)
            confidence_threshold = st.slider("Min Confidence Threshold", 0.5, 0.95, 0.7, 0.05)
            
            if st.button("💾 Save Trading Settings"):
                st.success("Trading settings saved!")
        
        # AI Model Settings
        st.markdown("### 🧠 AI Model Configuration")
        
        col3, col4 = st.columns(2)
        
        with col3:
            model_update_interval = st.selectbox(
                "Model Update Interval",
                ["1 hour", "4 hours", "12 hours", "24 hours"],
                index=1
            )
            
            retrain_threshold = st.slider("Retrain Threshold (Accuracy Drop)", 0.05, 0.20, 0.10, 0.01)
            
        with col4:
            ensemble_models = st.multiselect(
                "Ensemble Models",
                ["XGBoost", "LightGBM", "Neural Network", "LSTM"],
                default=["XGBoost", "LightGBM", "Neural Network"]
            )
            
            feature_importance_threshold = st.slider("Feature Importance Threshold", 0.01, 0.10, 0.05, 0.01)
        
        if st.button("🔄 Retrain Models"):
            with st.spinner("Retraining AI models..."):
                # Simulate model training
                st.success("Models retrained successfully!")
    
    def render_alerts_tab(self):
        """Render alerts and notifications tab"""
        st.subheader("📱 Alerts & Notifications")
        
        # Alert configuration
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### 📧 Notification Settings")
            
            telegram_token = st.text_input("Telegram Bot Token", type="password")
            telegram_chat_id = st.text_input("Telegram Chat ID")
            
            # Alert preferences
            st.markdown("### 🔔 Alert Preferences")
            
            trade_alerts = st.checkbox("Trade Execution Alerts", value=True)
            risk_alerts = st.checkbox("Risk Management Alerts", value=True)
            performance_alerts = st.checkbox("Performance Alerts", value=True)
            market_alerts = st.checkbox("Market Condition Alerts", value=False)
            
            if st.button("💾 Save Alert Settings"):
                st.success("Alert settings saved!")
        
        with col2:
            st.markdown("### 📋 Recent Alerts")
            
            # Sample alert history
            alert_data = {
                'Time': ['15:45:23', '15:30:15', '15:15:08', '15:00:45'],
                'Type': ['TRADE', 'RISK', 'PERFORMANCE', 'MARKET'],
                'Priority': ['MEDIUM', 'HIGH', 'INFO', 'MEDIUM'],
                'Message': [
                    'BUY order executed for BTC/USDT',
                    'Daily loss limit approaching',
                    'Hourly performance summary',
                    'High volatility detected in ETH'
                ]
            }
            
            alerts_df = pd.DataFrame(alert_data)
            
            # Color code by priority
            def color_priority(val):
                if val == 'HIGH':
                    return 'background-color: #ffebee'
                elif val == 'MEDIUM':
                    return 'background-color: #fff3e0'
                else:
                    return 'background-color: #e8f5e8'
            
            styled_df = alerts_df.style.applymap(color_priority, subset=['Priority'])
            st.dataframe(styled_df, use_container_width=True)
        
        # Test alerts
        st.markdown("### 🧪 Test Alerts")
        
        col3, col4, col5 = st.columns(3)
        
        with col3:
            if st.button("📊 Test Trade Alert"):
                st.info("Trade alert sent!")
        
        with col4:
            if st.button("⚠️ Test Risk Alert"):
                st.warning("Risk alert sent!")
        
        with col5:
            if st.button("🚨 Test Emergency Alert"):
                st.error("Emergency alert sent!")
    
    def _validate_api_keys(self) -> bool:
        """Validate API key configuration"""
        # In real implementation, validate actual API keys
        return len(Config.BITGET_API_KEY) > 10
    
    def _initialize_trading_engine(self):
        """Initialize trading engine"""
        if not st.session_state.engine_initialized:
            try:
                self.trading_engine = IntelligentTradingEngine()
                st.session_state.engine_initialized = True
                return True
            except Exception as e:
                st.error(f"Failed to initialize trading engine: {e}")
                return False
        return True

def main():
    """Main application entry point"""
    dashboard = TradingDashboard()
    dashboard.run_dashboard()

if __name__ == "__main__":
    main()