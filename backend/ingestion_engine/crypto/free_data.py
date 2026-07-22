import asyncio
import aiohttp
import logging
from typing import Dict, Any
from datetime import datetime, timezone

from infra.hybrid_broker.kafka_client import KafkaProducerManager
from core.config_watcher import HotConfig

logger = logging.getLogger(__name__)

class BinanceFreeDataFetcher:
    """
    Fetches valuable supplementary free data (Funding Rates, Open Interest)
    from Binance Futures REST API periodically without blocking the main stream.
    """
    REST_URL = "https://fapi.binance.com"

    def __init__(self, config_manager: HotConfig, kafka_producer: KafkaProducerManager):
        self.config_manager = config_manager
        self.kafka_producer = kafka_producer
        self.running = False
        self.enabled = False
        self.symbols = []
        
        self.config_manager.register_callback(self._on_config_change)

    def _on_config_change(self, config: Dict[str, Any]):
        crypto_config = config.get('ingestion', {}).get('crypto', {}).get('binance', {})
        self.enabled = crypto_config.get('enabled', False)
        self.symbols = [s.upper() for s in crypto_config.get('symbols', [])]

    async def fetch_open_interest(self, session: aiohttp.ClientSession, symbol: str):
        url = f"{self.REST_URL}/fapi/v1/openInterest?symbol={symbol}"
        try:
            async with session.get(url, timeout=5) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    metric = {
                        "timestamp": datetime.fromtimestamp(data.get('time', 0) / 1000, tz=timezone.utc).isoformat(),
                        "symbol": symbol,
                        "open_interest": float(data.get('openInterest', 0))
                    }
                    self.kafka_producer.produce('raw_metrics_topic', metric, key=symbol)
        except Exception as e:
            logger.error(f"Error fetching Open Interest for {symbol}: {e}")

    async def fetch_funding_rate(self, session: aiohttp.ClientSession, symbol: str):
        url = f"{self.REST_URL}/fapi/v1/premiumIndex?symbol={symbol}"
        try:
            async with session.get(url, timeout=5) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    metric = {
                        "timestamp": datetime.fromtimestamp(data.get('time', 0) / 1000, tz=timezone.utc).isoformat(),
                        "symbol": symbol,
                        "funding_rate": float(data.get('lastFundingRate', 0))
                    }
                    self.kafka_producer.produce('raw_metrics_topic', metric, key=symbol)
        except Exception as e:
            logger.error(f"Error fetching Funding Rate for {symbol}: {e}")

    async def start(self):
        self.running = True
        # Reuse a single session for all requests to save RAM/TCP overhead
        async with aiohttp.ClientSession() as session:
            while self.running:
                if self.enabled and self.symbols:
                    tasks = []
                    for sym in self.symbols:
                        tasks.append(self.fetch_open_interest(session, sym))
                        tasks.append(self.fetch_funding_rate(session, sym))
                    
                    if tasks:
                        # Concurrently fetch all extra data points
                        await asyncio.gather(*tasks)
                
                # Polling frequency: every 60 seconds (since OI/Funding don't tick by ms)
                await asyncio.sleep(60)

    async def stop(self):
        self.running = False
        logger.info("Stopped Free Data Fetcher.")
