import asyncio
import logging
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import redis
import json
from api.bitget_client import BitGetClient
from config.settings import Config

logger = logging.getLogger(__name__)

class DataCollector:
    def __init__(self):
        self.client = BitGetClient()
        self.redis_client = redis.from_url(Config.REDIS_URL)
        self.symbols = Config.get_trading_pairs()
        self.timeframes = Config.get_timeframes()
        
    async def collect_real_time_data(self, symbol: str) -> Dict:
        """Collect real-time market data"""
        try:
            # Get ticker data
            ticker = await self.client.get_ticker(symbol)
            
            # Get orderbook data
            orderbook = await self.client.get_orderbook(symbol)
            
            # Get recent trades (using OHLCV as proxy)
            recent_data = await self.client.get_market_data(symbol, '1m', limit=1)
            
            market_data = {
                'symbol': symbol,
                'timestamp': datetime.now().isoformat(),
                'price': ticker.get('price', 0),
                'volume': ticker.get('volume', 0),
                'bid': ticker.get('bid', 0),
                'ask': ticker.get('ask', 0),
                'spread': ticker.get('ask', 0) - ticker.get('bid', 0),
                'change_24h': ticker.get('percentage', 0),
                'orderbook': orderbook,
                'funding_rate': await self.client.get_funding_rate(symbol)
            }
            
            # Store in Redis for real-time access
            self.redis_client.setex(
                f"market_data:{symbol}", 
                60,  # 1 minute expiry
                json.dumps(market_data, default=str)
            )
            
            return market_data
            
        except Exception as e:
            logger.error(f"Error collecting real-time data for {symbol}: {e}")
            return {}
    
    async def collect_historical_data(self, symbol: str, timeframe: str, limit: int = 1000) -> pd.DataFrame:
        """Collect historical OHLCV data"""
        try:
            df = await self.client.get_market_data(symbol, timeframe, limit)
            
            if not df.empty:
                # Store in Redis with longer expiry
                key = f"historical_data:{symbol}:{timeframe}"
                self.redis_client.setex(
                    key,
                    3600,  # 1 hour expiry
                    df.to_json(orient='records', date_format='iso')
                )
                
                logger.info(f"Collected {len(df)} records for {symbol} {timeframe}")
            
            return df
            
        except Exception as e:
            logger.error(f"Error collecting historical data for {symbol}: {e}")
            return pd.DataFrame()
    
    async def get_cached_data(self, symbol: str, timeframe: str = None) -> Optional[pd.DataFrame]:
        """Get cached data from Redis"""
        try:
            if timeframe:
                key = f"historical_data:{symbol}:{timeframe}"
            else:
                key = f"market_data:{symbol}"
                
            cached_data = self.redis_client.get(key)
            
            if cached_data:
                if timeframe:
                    # Historical data
                    data = json.loads(cached_data)
                    df = pd.DataFrame(data)
                    df['timestamp'] = pd.to_datetime(df['timestamp'])
                    df.set_index('timestamp', inplace=True)
                    return df
                else:
                    # Real-time data
                    return json.loads(cached_data)
            
            return None
            
        except Exception as e:
            logger.error(f"Error getting cached data: {e}")
            return None
    
    async def collect_multiple_timeframes(self, symbol: str) -> Dict[str, pd.DataFrame]:
        """Collect data for multiple timeframes"""
        data = {}
        
        tasks = []
        for timeframe in self.timeframes:
            tasks.append(self.collect_historical_data(symbol, timeframe))
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        for i, result in enumerate(results):
            if isinstance(result, pd.DataFrame) and not result.empty:
                data[self.timeframes[i]] = result
        
        return data
    
    async def collect_market_sentiment_data(self) -> Dict:
        """Collect market sentiment indicators"""
        try:
            sentiment_data = {}
            
            # Collect data for major symbols
            major_symbols = ['BTC/USDT:USDT', 'ETH/USDT:USDT']
            
            for symbol in major_symbols:
                ticker = await self.client.get_ticker(symbol)
                orderbook = await self.client.get_orderbook(symbol, limit=50)
                
                # Calculate sentiment indicators
                bid_volume = sum([bid[1] for bid in orderbook['bids'][:10]])
                ask_volume = sum([ask[1] for ask in orderbook['asks'][:10]])
                
                sentiment_data[symbol] = {
                    'price_change_24h': ticker.get('percentage', 0),
                    'volume_24h': ticker.get('volume', 0),
                    'bid_ask_ratio': bid_volume / (ask_volume + 1e-10),
                    'spread_percentage': (ticker.get('ask', 0) - ticker.get('bid', 0)) / ticker.get('price', 1) * 100,
                    'funding_rate': await self.client.get_funding_rate(symbol)
                }
            
            # Store sentiment data
            self.redis_client.setex(
                'market_sentiment',
                300,  # 5 minutes expiry
                json.dumps(sentiment_data, default=str)
            )
            
            return sentiment_data
            
        except Exception as e:
            logger.error(f"Error collecting sentiment data: {e}")
            return {}
    
    async def run_continuous_collection(self):
        """Run continuous data collection"""
        logger.info("Starting continuous data collection...")
        
        while True:
            try:
                # Collect real-time data for all symbols
                real_time_tasks = [self.collect_real_time_data(symbol) for symbol in self.symbols]
                await asyncio.gather(*real_time_tasks, return_exceptions=True)
                
                # Collect sentiment data every 5 minutes
                if datetime.now().minute % 5 == 0:
                    await self.collect_market_sentiment_data()
                
                # Update historical data every hour
                if datetime.now().minute == 0:
                    for symbol in self.symbols:
                        await self.collect_multiple_timeframes(symbol)
                
                await asyncio.sleep(60)  # Collect every minute
                
            except Exception as e:
                logger.error(f"Error in continuous collection: {e}")
                await asyncio.sleep(60)
    
    def get_data_summary(self) -> Dict:
        """Get summary of available data"""
        summary = {
            'symbols': len(self.symbols),
            'timeframes': len(self.timeframes),
            'cached_datasets': []
        }
        
        # Check Redis for available datasets
        for symbol in self.symbols:
            for timeframe in self.timeframes:
                key = f"historical_data:{symbol}:{timeframe}"
                if self.redis_client.exists(key):
                    summary['cached_datasets'].append(f"{symbol}:{timeframe}")
        
        return summary