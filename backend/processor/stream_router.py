import json
import logging
import asyncio
import redis.asyncio as redis
from core.interfaces import IMessageBroker
from core.container import AppContainer
from core.hot_config import config_manager
from ingestion.models import MarketTick
from typing import List, Dict, Any, Union
import numpy as np

logger = logging.getLogger("StreamRouter")

class StreamRouter:
    """
    Routes high-frequency Signals to Redis (ultra-low latency).
    Routes Bulk Tick Data to Kafka (for TimescaleDB persistence).
    """
    def __init__(self, message_broker: IMessageBroker = None):
        self.redis_client = None
        self.message_broker = message_broker
        self.redis_url = config_manager.env.redis_url

    async def connect(self):
        try:
            self.redis_client = redis.from_url(self.redis_url)
            
            # Resolve message broker from IoC Container if not injected explicitly
            if not self.message_broker:
                self.message_broker = AppContainer.resolve(IMessageBroker)
            
            logger.info("StreamRouter connected to Redis and Message Broker.")
        except Exception as e:
            logger.error(f"Failed to connect StreamRouter to message brokers: {e}")

    async def route_signals(self, ticks: Union[List[MarketTick], np.ndarray]):
        """
        Pushes tick data to Redis Pub/Sub for immediate consumption by the Frontend.
        Supports both Pydantic models (MarketTick) and Numpy Structured Arrays for HFT zero-copy.
        """
        if not self.redis_client:
            return

        pipeline = self.redis_client.pipeline()
        stream_key = "stream:market_data"
        
        # Handle Numpy Structured Array (Zero-Copy)
        if isinstance(ticks, np.ndarray):
            for tick in ticks:
                symbol = tick['symbol']
                payload = json.dumps({
                    "symbol": symbol,
                    "bid_price": float(tick['bid']),
                    "ask_price": float(tick['ask']),
                    "bid_volume": float(tick['bid_vol']),
                    "ask_volume": float(tick['ask_vol']),
                    "timestamp": int(tick['timestamp_ms'])
                })
                channel = f"market_data:HFT:{symbol}"
                pipeline.publish(channel, payload)
                pipeline.xadd(stream_key, {"payload": payload}, maxlen=50000)
                pipeline.set(f"latest_price:HFT:{symbol}", payload, ex=60)
        
        # Handle Pydantic models
        else:
            for tick in ticks:
                channel = f"market_data:{tick.exchange}:{tick.symbol}"
                payload = tick.model_dump_json()
                pipeline.publish(channel, payload)
                pipeline.xadd(stream_key, {"payload": payload}, maxlen=50000)
                pipeline.set(f"latest_price:{tick.exchange}:{tick.symbol}", payload, ex=60)
        
        await pipeline.execute()

    async def route_bulk(self, candles: List[Dict[str, Any]]):
        """
        Pushes large batched DataFrames (serialized binary) to Message Broker for DB insertion.
        """
        if self.message_broker:
            for candle in candles:
                # Extract symbol for Kafka Partition Key (guarantees chronological order per symbol)
                symbol_key = candle.get('symbol', 'UNKNOWN')
                # Assuming 'raw_ohlcv_topic' is the topic for candles
                self.message_broker.produce("raw_ohlcv_topic", value=candle, key=symbol_key)
                
        logger.debug(f"Routed {len(candles)} candles to Message Broker.")

    async def close(self):
        if self.redis_client:
            await self.redis_client.close()
        if self.message_broker:
            self.message_broker.flush()
        logger.info("StreamRouter connections closed.")
