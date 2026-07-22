import asyncio
import logging
from typing import Any
from ingestors.core.ws_transport import WSTransport
from ingestors.providers.tv_adapter import TradingViewAdapter
from processor.tick_normalizer import TickNormalizer
from ingestors.core.models import MarketTick
from processor.batch_manager import BatchManager

logger = logging.getLogger(__name__)

class TVWSIngestor:
    """
    Layer 4 Main Entry Point.
    Injects Layer 2 (Transport, Adapter) and Layer 3 (Normalizer).
    Manages Backpressure via Queue.
    """
    def __init__(self, symbols: list[str], batch_manager: BatchManager):
        self.symbols = symbols
        self.batch_manager = batch_manager
        self.transport = WSTransport(name="TradingView WS")
        self.adapter = TradingViewAdapter()
        
        # Layer 4: Backpressure Management (Shedding Policy)
        self.queue: asyncio.Queue[MarketTick] = asyncio.Queue(maxsize=5000)
        self.tv_ws_url = "wss://data.tradingview.com/socket.io/websocket"

    async def _on_message(self, raw_message: str | bytes) -> None:
        """Callback for Transport Layer. Pushes to Normalizer, then Queue."""
        try:
            # Layer 2 Protocol Parsing
            events = self.adapter.parse_message(raw_message)
            
            for event in events:
                if event["type"] == "heartbeat":
                    # TV requires us to echo the exact ~h~ heartbeat back with ~m~ delimiters to keep connection alive!
                    hb_packet = event["data"]
                    formatted_hb = f"~m~{len(hb_packet)}~m~{hb_packet}"
                    await self.transport.send(formatted_hb)
                elif event["type"] == "data":
                    # Layer 3 Normalization
                    tick = TickNormalizer.normalize_tv_quote(event["data"])
                    if tick:
                        # Layer 4 Backpressure Handling
                        try:
                            self.queue.put_nowait(tick)
                        except asyncio.QueueFull:
                            # Shedding Policy: Drop oldest (stale) data
                            _ = self.queue.get_nowait()
                            self.queue.put_nowait(tick)
                            logger.warning("Queue full! Dropped stale tick.")
                            
        except Exception as e:
            logger.error(f"Error processing message: {e}")

    async def _process_queue(self):
        """Worker task to process normalized ticks from the queue and send to Redis in Micro-batches."""
        logger.info("Started Queue Processor Worker.")
        # BatchManager already handles routing, so we don't need to connect router here.
        while True:
            # Micro-batching: Wait for at least one tick
            tick = await self.queue.get()
            batch = [tick]
            self.queue.task_done()
            
            # Drain the queue to form a batch (Max 100 per batch for low latency)
            while not self.queue.empty() and len(batch) < 100:
                try:
                    next_tick = self.queue.get_nowait()
                    batch.append(next_tick)
                    self.queue.task_done()
                except asyncio.QueueEmpty:
                    break
            
            try:
                # Log to terminal for Verification 1
                logger.info(f"[Live Batch] Sending {len(batch)} ticks to Redis. Last symbol: {batch[-1].symbol} | Bid: {batch[-1].bid:.5f}")
                
                # Push to BatchManager for OHLCV Aggregation (Layer 4.3)
                from backend.ingestion.models import MarketTick as PydanticMarketTick
                
                for t in batch:
                    pydantic_tick = PydanticMarketTick(
                        symbol=t.symbol,
                        exchange="oanda", # TV Oanda data
                        bid_price=t.bid,
                        ask_price=t.ask,
                        bid_volume=t.volume,
                        ask_volume=t.volume,
                    )
                    await self.batch_manager.add_tick(pydantic_tick)
                
            except Exception as e:
                logger.error(f"Error routing batch: {e}")

    async def _authenticate_and_subscribe(self):
        """Sends auth and subscription packets upon connection."""
        # Wait a moment for connection to establish fully
        await asyncio.sleep(1)
        
        await self.transport.send(self.adapter.build_auth_payload())
        await self.transport.send(self.adapter.build_create_session_payload())
        await self.transport.send(self.adapter.build_set_fields_payload())
        
        for symbol in self.symbols:
            await self.transport.send(self.adapter.build_subscribe_payload(symbol))
            logger.info(f"Subscribed to {symbol}")

    async def run(self):
        """Starts the ingestion engine."""
        # Start the queue processor in the background
        asyncio.create_task(self._process_queue())
        
        # Start auth loop in background to trigger when transport connects
        asyncio.create_task(self._authenticate_and_subscribe())
        
        # Start Transport listening
        logger.info("Starting TV WebSocket Ingestor...")
        await self.transport.listen(self.tv_ws_url, self._on_message)

# To run it standalone for testing:
# if __name__ == "__main__":
#     logging.basicConfig(level=logging.INFO)
#     ingestor = TVWSIngestor(symbols=["OANDA:EURUSD"])
#     asyncio.run(ingestor.run())
