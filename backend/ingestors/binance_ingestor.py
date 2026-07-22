import asyncio
import websockets
import json
import logging
from ingestors.base_ingestor import BaseIngestor

logger = logging.getLogger(__name__)

class BinanceIngestor(BaseIngestor):
    def __init__(self, symbols: list):
        super().__init__(name="Binance")
        self.symbols = [s.lower() for s in symbols]
        self.ws = None

    async def connect(self):
        # We subscribe to multiple streams for each symbol: depth (L2) and trade (Tick)
        streams = []
        for sym in self.symbols:
            # Note: For real HFT, we use depth20@100ms or raw depth stream
            streams.append(f"{sym}@depth20@100ms")
            streams.append(f"{sym}@trade")
            streams.append(f"{sym}@kline_1m") # OHLCV fallback
            
        stream_param = "/".join(streams)
        self.ws_url = f"wss://stream.binance.com:9443/stream?streams={stream_param}"
        
        self.ws = await websockets.connect(self.ws_url)

    async def disconnect(self):
        if self.ws:
            await self.ws.close()

    async def stream_data(self):
        """Listens to Binance WS and dumps to Layer 2 Buffer"""
        async for message in self.ws:
            # We don't parse deeply here to save CPU cycles. 
            # We just decode JSON and push to Layer 2. Parsing happens in Layer 3.
            try:
                raw_data = json.loads(message)
                self.push_to_buffer(raw_data)
            except json.JSONDecodeError:
                logger.error("Failed to decode Binance WS message")
