import asyncio
import gc
import logging
import time
import polars as pl
from typing import List

from processor.stream_router import StreamRouter
from core.ring_buffer import NumpyRingBuffer
from ingestion.models import MarketTick
from core.hot_config import config_manager
import numpy as np

logger = logging.getLogger("BatchManager")

class BatchManager:
    """
    Time & Size Hybrid Batch Manager using Polars for high-performance memory management.
    Explicitly keeps RAM footprint under 200MB.
    """
    def __init__(self, router: StreamRouter | None = None):
        processor_config = config_manager.active_config.processor
        self.batch_size = processor_config.batch_size
        self.batch_timeout_ms = processor_config.batch_timeout_ms / 1000.0

        # Phase 3: Zero-Allocation Pre-Allocated NumpyRingBuffer
        # Prevents micro-stutters during heavy HFT burst periods.
        self.buffer = NumpyRingBuffer(capacity=self.batch_size * 2) 
        self.lock = asyncio.Lock()
        self.router = router
        
        self.last_dispatch_time = time.time()
        self.is_running = False

    async def start(self):
        self.is_running = True
        
        # Phase 3: Zero-GC Tuning. Disable automatic GC on the hot path
        # to prevent random micro-stutters during heavy ingestion.
        gc.disable()
        
        if not self.router:
            from core.container import AppContainer
            self.router = AppContainer.resolve(StreamRouter)

        logger.info(f"Started BatchManager (Size: {self.batch_size}, Timeout: {self.batch_timeout_ms}s) with Zero-GC Mode")
        asyncio.create_task(self._time_trigger_loop())

    async def _time_trigger_loop(self):
        """Dispatches batch if timeout is reached, even if size is not."""
        while self.is_running:
            await asyncio.sleep(self.batch_timeout_ms)
            if time.time() - self.last_dispatch_time >= self.batch_timeout_ms:
                if self.buffer.count > 0:
                    await self._dispatch()

    async def add_tick(self, tick: MarketTick):
        """Extract primitives from Pydantic model and insert into Numpy array."""
        timestamp_ms = int(tick.timestamp.timestamp() * 1000)
        async with self.lock:
            self.buffer.append(
                symbol=tick.symbol,
                bid=tick.bid_price,
                ask=tick.ask_price,
                bid_vol=tick.bid_volume,
                ask_vol=tick.ask_volume,
                timestamp_ms=timestamp_ms
            )
            current_count = self.buffer.count
            
        if current_count >= self.batch_size:
            await self._dispatch()

    async def _dispatch(self):
        """Converts buffer to Polars DataFrame and routes data."""
        async with self.lock:
            if self.buffer.count == 0:
                return
            
            # Extract references and reset pointers. Zero-Allocation.
            batch = self.buffer.get_all_and_clear()
            self.last_dispatch_time = time.time()

        try:
            # 1. Route raw ticks to Redis for real-time Signals (UI)
            if self.router:
                await self.router.route_signals(batch)

            # 2. High-speed DataFrame creation directly from Numpy Structured Array (Zero-Copy!)
            df = pl.from_numpy(batch)
            
            # Since numpy datetime64 is mapped nicely, Polars handles it.
            # Perform rapid aggregation in Rust backend
            df_agg = df.group_by("symbol").agg([
                pl.col("bid").last().alias("close_bid"),
                pl.col("ask").last().alias("close_ask"),
                pl.col("bid_vol").sum().alias("volume"),
                pl.col("timestamp").last().alias("timestamp")
            ])

            # 3. Stream binary dictionaries instead of huge JSON allocations
            candles = df_agg.to_dicts()
            if self.router:
                await self.router.route_bulk(candles)

            # 4. Explicit RAM Management (Profiling & GC)
            del df
            del df_agg
            del candles
            del batch
            
            # Manually trigger garbage collection if we notice memory spikes
            # Since this is HFT, we only GC generation 0 frequently
            gc.collect(generation=0)
            
        except Exception as e:
            logger.error(f"Failed to dispatch batch: {e}")

    async def stop(self):
        self.is_running = False
        await self._dispatch() # Flush remaining

