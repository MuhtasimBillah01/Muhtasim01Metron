import aiohttp
import json
import logging
import asyncio
from typing import Dict, Any
from infra.hybrid_broker.kafka_client import KafkaProducerManager
from core.config_watcher import HotConfig

logger = logging.getLogger(__name__)

class OandaStreamer:
    """
    1000% Professional Oanda HTTP Streaming API Client.
    Fetches real-time Forex ticks and pushes to Kafka.
    """
    def __init__(self, token: str, account_id: str, config_manager: HotConfig, kafka_producer: KafkaProducerManager):
        self.token = token
        self.account_id = account_id
        # Use Oanda v20 Streaming API
        self.url = f"https://stream-fxtrade.oanda.com/v3/accounts/{self.account_id}/pricing/stream"
        self.headers = {"Authorization": f"Bearer {self.token}"}
        
        self.config_manager = config_manager
        self.kafka_producer = kafka_producer
        self.running = False
        self.symbols = []
        self.config_manager.register_callback(self._on_config_change)

    def _on_config_change(self, config: Dict[str, Any]):
        forex_config = config.get('ingestion', {}).get('forex', {}).get('oanda', {})
        if forex_config.get('enabled', False):
            self.symbols = [s.upper() for s in forex_config.get('symbols', [])]
        else:
            self.symbols = []

    async def start_streaming(self):
        if not self.symbols:
            logger.warning("No Oanda symbols configured. Waiting...")
            await asyncio.sleep(5)
            return

        self.running = True
        params = {"instruments": ",".join(self.symbols)}
        
        async with aiohttp.ClientSession() as session:
            async with session.get(self.url, headers=self.headers, params=params, timeout=None) as response:
                if response.status != 200:
                    error_msg = await response.text()
                    raise Exception(f"Oanda Stream Connection Failed: HTTP {response.status} - {error_msg}")
                
                logger.info(f"Oanda Stream Connected for {self.symbols}.")
                
                # Read infinite streaming response chunk by chunk
                async for line in response.content:
                    if not self.running:
                        break
                    if line:
                        try:
                            data = json.loads(line.decode('utf-8'))
                            if data.get('type') == 'PRICE':
                                # Transform to our Universal Tick Schema
                                tick = {
                                    "timestamp": data['time'],
                                    "symbol": data['instrument'],
                                    "price": float(data['closeoutAsk']),
                                    "qty": 1.0, 
                                    "is_buyer_maker": 0,
                                    "liquidation_flag": 0
                                }
                                self.kafka_producer.produce('raw_ticks_topic', tick, key=tick['symbol'])
                        except json.JSONDecodeError:
                            continue
                        except Exception as e:
                            logger.error(f"Error processing Oanda tick: {e}")

    async def stop(self):
        self.running = False
