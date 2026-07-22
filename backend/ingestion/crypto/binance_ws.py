import asyncio
import json
import logging
from datetime import datetime, timezone
import websockets
from pydantic import ValidationError

from backend.ingestion.base_streamer import BaseStreamer
from backend.ingestion.models import MarketTick
from backend.core.hot_config import config_manager
from backend.core.container import AppContainer
from backend.processor.batch_manager import BatchManager

logger = logging.getLogger("BinanceStreamer")

class BinanceStreamer(BaseStreamer):
    def __init__(self):
        super().__init__(exchange_name="binance")
        self.ws = None

    def _get_stream_url(self) -> str:
        base_url = self.config.base_url_ws or "wss://stream.binance.com:9443/ws"
        pairs = self.config.active_pairs
        if not pairs:
            raise ValueError("No active pairs configured for Binance.")
        
        # Binance expects lowercase symbols for streams, e.g. btcusdt@bookTicker
        streams = "/".join([f"{pair.lower()}@bookTicker" for pair in pairs])
        return f"{base_url}/{streams}"

    async def connect(self):
        url = self._get_stream_url()
        logger.info(f"Connecting to Binance WS: {url}")
        self.ws = await websockets.connect(url, ping_interval=20, ping_timeout=10)
        logger.info("Successfully connected to Binance WS.")

    async def stream(self):
        if not self.ws:
            return
        async for message in self.ws:
            try:
                data = json.loads(message)
                # Parse Binance bookTicker payload
                # {
                #   "u":400900217, "s":"BTCUSDT", "b":"25201.00", "B":"31.21", "a":"25205.00", "A":"40.33"
                # }
                
                if "s" not in data:
                    continue # Not a bookTicker event
                
                tick = MarketTick(
                    symbol=data["s"],
                    exchange="binance",
                    bid_price=float(data["b"]),
                    ask_price=float(data["a"]),
                    bid_volume=float(data["B"]),
                    ask_volume=float(data["A"]),
                    timestamp=datetime.now(timezone.utc)
                )
                
                # Route this to the BatchManager / StreamRouter
                batch_manager = AppContainer.resolve(BatchManager)
                await batch_manager.add_tick(tick)
                logger.debug(f"Routed Binance Tick: {tick.symbol} Mid={tick.mid_price}")
                
            except ValidationError as ve:
                self.push_to_dlq(message, f"Validation Error: {ve}")
            except Exception as e:
                self.push_to_dlq(message, f"Parsing Error: {e}")

    async def close(self):
        if self.ws:
            await self.ws.close()
            logger.info("Binance WS connection closed.")
