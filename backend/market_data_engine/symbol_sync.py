import logging
import requests
import json
import datetime
from db_session import SessionLocal
import models
from .clients import BinanceClient, MT5Client, OandaClient, YFinanceClient

logger = logging.getLogger(__name__)

try:
    import redis
    import os
    redis_host = os.getenv('REDIS_HOST', 'redis')
    redis_client = redis.Redis(host=redis_host, port=6379, db=0, socket_timeout=1, protocol=2)
except ImportError:
    redis_client = None


class MarketDataRouter:
    def __init__(self):
        self.binance = BinanceClient()
        self.mt5 = MT5Client()
        self.oanda = OandaClient()
        
    def fetch_data(self, market, symbol, timeframe, count=100):
        # Even if market says crypto, if it's on Binance, we route to binance client
        # The frontend unified symbol will map it correctly.
        if market == "crypto" or (market in ["commodity", "stock"] and ":USDT" in symbol):
            # Try Binance First (Supports Crypto Spot, Crypto Futures, and Tokenized Stocks/Metals)
            data = self.binance.fetch_ohlcv(symbol, timeframe, count)
            if not data:
                logger.info(f"Binance unavailable/failed. Ultimate fallback to YFinance for {symbol}")
                yfinance_client = YFinanceClient()
                data = yfinance_client.fetch_ohlcv(symbol, timeframe, count)
            return data
            
        elif market in ["forex", "commodity", "stock"]:
            # Dual Pipeline logic: Try Oanda first, fallback to MT5
            if self.oanda.is_configured():
                logger.info(f"Using Oanda for {symbol}")
                tf_map = {"1m": "M1", "5m": "M5", "15m": "M15", "30m": "M30", "1h": "H1", "4h": "H4", "1d": "D", "1w": "W"}
                oanda_granularity = tf_map.get(timeframe.lower() if timeframe else "1h", "H1")
                return self.oanda.fetch_ohlcv(symbol, oanda_granularity, count)
            else:
                logger.info(f"Oanda not configured. Falling back to MT5 for {symbol}")
                mt5_timeframe = getattr(self.mt5, 'TIMEFRAME_H1', 16385)
                data = self.mt5.fetch_ohlcv(symbol, mt5_timeframe, count)
                
                # Ultimate Fallback
                if not data:
                    logger.info(f"MT5 unavailable/failed. Ultimate fallback to YFinance for {symbol}")
                    yfinance_client = YFinanceClient()
                    data = yfinance_client.fetch_ohlcv(symbol, timeframe, count)
                    
                return data
        else:
            logger.error(f"Unsupported market type: {market}")
            return []

    def fetch_and_sync_symbols(self):
        """Fetches symbols from exchanges, intelligently classifies them, and saves to DB/Redis."""
        logger.info("Starting background symbol sync (Universal Domain Architecture)...")
        db = SessionLocal()
        try:
            symbols_to_add = []
            
            # 1. Binance Spot
            spot_urls = ["https://api.binance.com/api/v3/exchangeInfo", "https://api1.binance.com/api/v3/exchangeInfo"]
            spot_fetched = False
            for url in spot_urls:
                try:
                    res = requests.get(url, timeout=5)
                    if res.status_code == 200:
                        data = res.json()
                        for s in data.get('symbols', []):
                            if s.get('status') == 'TRADING' and s['quoteAsset'] == 'USDT':
                                # Generate Unified Format
                                symbols_to_add.append({
                                    'exchange': 'binance',
                                    'symbol': f"{s['baseAsset']}/{s['quoteAsset']}",
                                    'name': f"{s['baseAsset']}/{s['quoteAsset']} (Spot)",
                                    'market_type': 'crypto',
                                    'mode': 'spot'
                                })
                        spot_fetched = True
                        logger.info(f"Successfully fetched Binance Spot markets dynamically from {url}")
                        break
                except Exception:
                    continue
            
            # 2. Binance Futures (Multi-Asset Intelligence)
            futures_urls = ["https://fapi.binance.com/fapi/v1/exchangeInfo", "https://fapi1.binance.com/fapi/v1/exchangeInfo"]
            futures_fetched = False
            for url in futures_urls:
                try:
                    res = requests.get(url, timeout=5)
                    if res.status_code == 200:
                        data = res.json()
                        for s in data.get('symbols', []):
                            if s.get('status') == 'TRADING' and s['quoteAsset'] == 'USDT':
                                base = s['baseAsset']
                                quote = s['quoteAsset']
                                
                                # Multi-Asset Intelligence
                                market_type = 'crypto'
                                mode = 'futures'
                                display_suffix = "Futures"
                                
                                if base in ["XAU", "XAG", "GOLD", "SILVER"]:
                                    market_type = 'commodity'
                                    mode = 'metals'
                                    display_suffix = "Binance Futures"
                                elif base in ["SP500", "NDX", "DJI"]:
                                    market_type = 'stock'
                                    mode = 'equities'
                                    display_suffix = "Binance Tokens"
                                
                                symbols_to_add.append({
                                    'exchange': 'binance',
                                    'symbol': f"{base}/{quote}:USDT",
                                    'name': f"{base}/{quote} ({display_suffix})",
                                    'market_type': market_type,
                                    'mode': mode
                                })
                        futures_fetched = True
                        logger.info(f"Successfully fetched Binance Futures Multi-Asset dynamically from {url}")
                        break
                except Exception:
                    continue
                
            # 3. Oanda/Forex Fallback Generation
            oanda = OandaClient()
            if oanda.is_configured():
                try:
                    res = requests.get(f"{oanda.base_url}/v3/instruments", headers=oanda.headers, timeout=5)
                    if res.status_code == 200:
                        for s in res.json().get('instruments', []):
                            market_type = 'forex' if s['type'] == 'CURRENCY' else 'commodity'
                            mode = 'metals' if s['type'] == 'METAL' else 'standard'
                            
                            raw_name = s['name'] # EUR_USD
                            unified = raw_name.replace("_", "/")
                            
                            symbols_to_add.append({
                                'exchange': 'oanda',
                                'symbol': unified,
                                'name': f"{unified} (Forex)",
                                'market_type': market_type,
                                'mode': mode
                            })
                        logger.info("Successfully fetched Oanda symbols dynamically.")
                except Exception as e:
                    logger.error(f"Error fetching Oanda symbols: {e}")
            else:
                symbols_to_add.append({
                    'exchange': 'oanda',
                    'symbol': 'EUR/USD',
                    'name': 'EUR/USD (Forex)',
                    'market_type': 'forex',
                    'mode': 'standard'
                })
                symbols_to_add.append({
                    'exchange': 'oanda',
                    'symbol': 'XAU/USD',
                    'name': 'XAU/USD (Gold)',
                    'market_type': 'commodity',
                    'mode': 'metals'
                })

            # Sync to Database
            db.query(models.MarketSymbol).delete()
            db_objects = [models.MarketSymbol(**s) for s in symbols_to_add]
            db.add_all(db_objects)
            db.commit()
            
            # Sync to Redis
            if redis_client:
                redis_client.delete("symbols:all")
                for s in symbols_to_add:
                    redis_client.lpush("symbols:all", json.dumps(s))
                redis_client.expire("symbols:all", 21600)
                logger.info("Successfully synced universal symbols to DB and Redis.")
                
        except Exception as e:
            logger.error(f"Error syncing symbols: {e}")
        finally:
            db.close()
