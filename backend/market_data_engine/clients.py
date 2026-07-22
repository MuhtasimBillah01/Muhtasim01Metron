import ccxt
import logging
import os
import requests

try:
    import MetaTrader5 as mt5
except ImportError:
    mt5 = None

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class BinanceClient:
    def __init__(self, api_key=None, api_secret=None):
        self.exchange = ccxt.binance({
            'apiKey': api_key or "",
            'secret': api_secret or "",
            'enableRateLimit': True,
        })
        
    def fetch_ohlcv(self, symbol, timeframe='1h', limit=100):
        try:
            # Primary Method: CCXT
            # symbol format expected: BTC/USDT (Spot) or BTC/USDT:USDT (Futures)
            
            # Identify if it is futures by the CCXT standard ':USDT' suffix
            is_futures = ":USDT" in symbol
            
            # Configure CCXT options dynamically based on the symbol
            if is_futures:
                self.exchange.options['defaultType'] = 'future'
            else:
                self.exchange.options['defaultType'] = 'spot'
                
            return self.exchange.fetch_ohlcv(symbol, timeframe, limit=limit)
        except Exception as e:
            logger.error(f"Error fetching CCXT OHLCV: {e}. Initiating multi-URL fallback...")
            
            # Fallback Method: Raw requests with alternate URLs to bypass network blocks
            interval = timeframe
            if interval == '1d': interval = '1d' 
            
            # Convert universal symbol (BTC/USDT or BTC/USDT:USDT) to Binance Raw (BTCUSDT)
            raw_symbol = symbol.replace("/", "").replace(":USDT", "").upper()
            
            if is_futures:
                urls = [
                    "https://fapi.binance.com/fapi/v1/klines",
                    "https://fapi1.binance.com/fapi/v1/klines",
                    "https://fapi2.binance.com/fapi/v1/klines"
                ]
            else:
                urls = [
                    "https://api.binance.com/api/v3/klines",
                    "https://api1.binance.com/api/v3/klines",
                    "https://api2.binance.com/api/v3/klines",
                    "https://api3.binance.com/api/v3/klines",
                    "https://data-api.binance.vision/api/v3/klines"
                ]
            
            for url in urls:
                try:
                    res = requests.get(url, params={"symbol": raw_symbol, "interval": interval, "limit": limit}, timeout=5)
                    if res.status_code == 200:
                        data = res.json()
                        formatted = []
                        for row in data:
                            formatted.append([
                                row[0],          # timestamp
                                float(row[1]),   # open
                                float(row[2]),   # high
                                float(row[3]),   # low
                                float(row[4]),   # close
                                float(row[5])    # volume
                            ])
                        logger.info(f"Successfully fetched OHLCV via fallback: {url}")
                        return formatted
                except Exception:
                    continue
                    
            logger.error("All CCXT and Fallback URL attempts failed for Binance OHLCV.")
            return []

class MT5Client:
    def __init__(self, account=None, password=None, server=None):
        self.account = int(account) if account else None
        self.password = password
        self.server = server

    def connect(self):
        if mt5 is None:
            logger.warning("MT5 module not available on this platform.")
            return False
        if not mt5.initialize(): # type: ignore
            logger.error("MT5 initialize() failed")
            return False
        if self.account and self.password and self.server:
            authorized = mt5.login(self.account, password=self.password, server=self.server) # type: ignore
            if not authorized:
                logger.error(f"MT5 failed to connect to account {self.account}")
                return False
        return True

    def fetch_ohlcv(self, symbol, timeframe=None, count=100):
        if timeframe is None:
            timeframe = getattr(mt5, 'TIMEFRAME_H1', 16385)

        if not self.connect():
            return []
        
        # Translate Unified symbol to MT5 raw (usually stripped of slash, e.g. EURUSD)
        # In a real prod setup, MT5 might require XAUUSD.m, we assume basic stripped format here
        raw_symbol = symbol.replace("/", "").replace(":USDT", "")

        rates = mt5.copy_rates_from_pos(raw_symbol, timeframe, 0, count) # type: ignore
        mt5.shutdown() # type: ignore
        
        if rates is None:
            logger.error(f"Failed to fetch rates for {raw_symbol}")
            return []
            
        formatted_rates = []
        for r in rates:
            formatted_rates.append([
                r['time'] * 1000, # MS timestamp
                r['open'],
                r['high'],
                r['low'],
                r['close'],
                r['tick_volume']
            ])
        return formatted_rates

class OandaClient:
    def __init__(self, api_key=None, account_id=None, environment="practice"):
        self.api_key = api_key or os.getenv("OANDA_API_TOKEN")
        self.account_id = account_id or os.getenv("OANDA_ACCOUNT_ID")
        self.base_url = "https://api-fxpractice.oanda.com" if environment == "practice" else "https://api-fxtrade.oanda.com"
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

    def is_configured(self):
        return bool(self.api_key and self.account_id)

    def fetch_ohlcv(self, symbol, granularity="H1", count=100):
        if not self.is_configured():
            logger.error("OandaClient is not configured (API key or Account ID missing)")
            return []
            
        # Oanda requires underscore format: EUR_USD
        raw_symbol = symbol.replace("/", "_")
            
        url = f"{self.base_url}/v3/instruments/{raw_symbol}/candles"
        params = {
            "count": count,
            "price": "M", 
            "granularity": granularity
        }
        
        try:
            response = requests.get(url, headers=self.headers, params=params)
            response.raise_for_status()
            data = response.json()
            
            formatted_rates = []
            for candle in data.get('candles', []):
                if candle['complete']:
                    from dateutil import parser
                    dt = parser.parse(candle['time'])
                    ts = int(dt.timestamp() * 1000)
                    
                    c = candle['mid']
                    formatted_rates.append([
                        ts,
                        float(c['o']),
                        float(c['h']),
                        float(c['l']),
                        float(c['c']),
                        candle['volume']
                    ])
            return formatted_rates
        except Exception as e:
            logger.error(f"Error fetching Oanda OHLCV for {raw_symbol}: {e}")
            return []

class YFinanceClient:
    def fetch_ohlcv(self, symbol, timeframe="1m", count=100):
        try:
            # Map Universal Symbol to YFinance format
            # EUR/USD -> EURUSD=X
            # XAU/USD -> GC=F
            # BTC/USDT -> BTC-USD
            yf_symbol = symbol.replace("/", "").replace(":USDT", "").upper()
            
            if yf_symbol in ["EURUSD", "GBPUSD", "USDJPY"]:
                yf_symbol += "=X"
            elif yf_symbol == "XAUUSD":
                yf_symbol = "GC=F" # Gold futures proxy
            elif yf_symbol.endswith("USDT"):
                yf_symbol = yf_symbol.replace("USDT", "-USD")
                
            interval_map = {"1m": "1m", "5m": "5m", "15m": "15m", "1h": "60m", "1d": "1d"}
            interval = interval_map.get(timeframe.lower(), "60m")
            
            range_val = "5d" if interval == "1m" else "60d"
            
            url = f"https://query1.finance.yahoo.com/v8/finance/chart/{yf_symbol}?range={range_val}&interval={interval}"
            res = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'}, timeout=5)
            if res.status_code != 200:
                return []
                
            data = res.json()
            if not data.get('chart', {}).get('result'):
                return []
                
            quotes = data['chart']['result'][0]
            timestamps = quotes.get('timestamp', [])
            indicators = quotes.get('indicators', {}).get('quote', [{}])[0]
            
            if not timestamps or not indicators.get('open'):
                return []
                
            formatted = []
            for i in range(len(timestamps)):
                if indicators['open'][i] is not None:
                    formatted.append([
                        timestamps[i] * 1000,
                        float(indicators['open'][i]),
                        float(indicators['high'][i]),
                        float(indicators['low'][i]),
                        float(indicators['close'][i]),
                        float(indicators.get('volume', [0])[i] or 0)
                    ])
            return formatted[-count:]
        except Exception as e:
            logger.error(f"YFinance fallback fetch error: {e}")
            return []
