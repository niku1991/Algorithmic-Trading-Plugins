import ccxt
import asyncio
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
import pandas as pd
from config.settings import Config

logger = logging.getLogger(__name__)

class BitGetClient:
    def __init__(self):
        self.exchange = ccxt.bitget({
            'apiKey': Config.BITGET_API_KEY,
            'secret': Config.BITGET_SECRET_KEY,
            'password': Config.BITGET_PASSPHRASE,
            'sandbox': Config.BITGET_SANDBOX,
            'enableRateLimit': True,
            'options': {
                'defaultType': 'swap',  # For futures trading
            }
        })
        
    async def get_account_balance(self) -> Dict[str, float]:
        """Get account balance"""
        try:
            balance = self.exchange.fetch_balance()
            return {
                'total': balance['total']['USDT'],
                'free': balance['free']['USDT'],
                'used': balance['used']['USDT']
            }
        except Exception as e:
            logger.error(f"Error fetching balance: {e}")
            return {'total': 0, 'free': 0, 'used': 0}
    
    async def get_market_data(self, symbol: str, timeframe: str, limit: int = 500) -> pd.DataFrame:
        """Fetch OHLCV data"""
        try:
            ohlcv = self.exchange.fetch_ohlcv(symbol, timeframe, limit=limit)
            df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            df.set_index('timestamp', inplace=True)
            return df
        except Exception as e:
            logger.error(f"Error fetching market data for {symbol}: {e}")
            return pd.DataFrame()
    
    async def get_orderbook(self, symbol: str, limit: int = 100) -> Dict[str, Any]:
        """Get order book data"""
        try:
            orderbook = self.exchange.fetch_order_book(symbol, limit)
            return {
                'bids': orderbook['bids'][:10],  # Top 10 bids
                'asks': orderbook['asks'][:10],  # Top 10 asks
                'timestamp': orderbook['timestamp']
            }
        except Exception as e:
            logger.error(f"Error fetching orderbook for {symbol}: {e}")
            return {'bids': [], 'asks': [], 'timestamp': None}
    
    async def get_ticker(self, symbol: str) -> Dict[str, float]:
        """Get ticker information"""
        try:
            ticker = self.exchange.fetch_ticker(symbol)
            return {
                'price': ticker['last'],
                'bid': ticker['bid'],
                'ask': ticker['ask'],
                'volume': ticker['baseVolume'],
                'change': ticker['change'],
                'percentage': ticker['percentage']
            }
        except Exception as e:
            logger.error(f"Error fetching ticker for {symbol}: {e}")
            return {}
    
    async def place_market_order(self, symbol: str, side: str, amount: float, leverage: int = 1) -> Dict[str, Any]:
        """Place a market order"""
        try:
            # Set leverage first
            await self.set_leverage(symbol, leverage)
            
            order = self.exchange.create_market_order(symbol, side, amount)
            logger.info(f"Market order placed: {side} {amount} {symbol}")
            return order
        except Exception as e:
            logger.error(f"Error placing market order: {e}")
            return {}
    
    async def place_limit_order(self, symbol: str, side: str, amount: float, price: float, leverage: int = 1) -> Dict[str, Any]:
        """Place a limit order"""
        try:
            # Set leverage first
            await self.set_leverage(symbol, leverage)
            
            order = self.exchange.create_limit_order(symbol, side, amount, price)
            logger.info(f"Limit order placed: {side} {amount} {symbol} at {price}")
            return order
        except Exception as e:
            logger.error(f"Error placing limit order: {e}")
            return {}
    
    async def set_leverage(self, symbol: str, leverage: int) -> bool:
        """Set leverage for a symbol"""
        try:
            self.exchange.set_leverage(leverage, symbol)
            return True
        except Exception as e:
            logger.error(f"Error setting leverage: {e}")
            return False
    
    async def close_position(self, symbol: str) -> Dict[str, Any]:
        """Close all positions for a symbol"""
        try:
            positions = await self.get_positions(symbol)
            results = []
            
            for position in positions:
                if position['size'] != 0:
                    side = 'sell' if position['side'] == 'long' else 'buy'
                    result = await self.place_market_order(symbol, side, abs(position['size']))
                    results.append(result)
            
            return {'closed_positions': len(results), 'orders': results}
        except Exception as e:
            logger.error(f"Error closing positions: {e}")
            return {}
    
    async def get_positions(self, symbol: str = None) -> List[Dict[str, Any]]:
        """Get current positions"""
        try:
            positions = self.exchange.fetch_positions(symbol)
            return [pos for pos in positions if pos['size'] != 0]
        except Exception as e:
            logger.error(f"Error fetching positions: {e}")
            return []
    
    async def get_open_orders(self, symbol: str = None) -> List[Dict[str, Any]]:
        """Get open orders"""
        try:
            orders = self.exchange.fetch_open_orders(symbol)
            return orders
        except Exception as e:
            logger.error(f"Error fetching open orders: {e}")
            return []
    
    async def cancel_order(self, order_id: str, symbol: str) -> bool:
        """Cancel an order"""
        try:
            self.exchange.cancel_order(order_id, symbol)
            logger.info(f"Order {order_id} cancelled")
            return True
        except Exception as e:
            logger.error(f"Error cancelling order {order_id}: {e}")
            return False
    
    async def get_trading_fees(self, symbol: str) -> Dict[str, float]:
        """Get trading fees for a symbol"""
        try:
            fees = self.exchange.fetch_trading_fees()
            return fees.get(symbol, {'maker': 0.0002, 'taker': 0.0006})  # Default BitGet fees
        except Exception as e:
            logger.error(f"Error fetching trading fees: {e}")
            return {'maker': 0.0002, 'taker': 0.0006}
    
    async def get_funding_rate(self, symbol: str) -> float:
        """Get current funding rate"""
        try:
            funding_rate = self.exchange.fetch_funding_rate(symbol)
            return funding_rate['fundingRate']
        except Exception as e:
            logger.error(f"Error fetching funding rate for {symbol}: {e}")
            return 0.0