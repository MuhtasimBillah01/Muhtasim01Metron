import asyncio
import json
import logging
import redis.asyncio as redis
from redis.exceptions import ResponseError
from datetime import datetime, timezone
from sqlalchemy import insert, text

from backend.core.hot_config import config_manager
from backend.engines.ta_smc_engine.aggregator import aggregator
from backend.db_session import SessionLocal
from backend.database.models import OHLCVDataDB, MarketTickDB
from sqlalchemy.dialects.postgresql import insert as pg_insert

logger = logging.getLogger("FeedListener")

class FeedListener:
    """
    Phase 3.3 & 3.4: Resilient Stream Listener & Backpressured Archiver.
    Uses Redis Consumer Groups (XREADGROUP) for At-Least-Once Delivery guarantees.
    """
    def __init__(self):
        self.redis_url = config_manager.env.redis_url
        self.stream_key = "stream:market_data"
        self.consumer_group = "ta_engine_group"
        self.consumer_name = "worker-1"
        self.redis_client: redis.Redis | None = None
        
        self.batch_queue = [] # Buffers closed candles
        self.tick_queue = []  # Buffers raw ticks for MarketTickDB
        self.pending_xacks = [] # Buffers XACKs until DB commit is successful
        
        self._db_task = None
        self._is_running = False

    async def connect(self):
        self.redis_client = redis.from_url(self.redis_url)
        
        # Ensure the consumer group exists
        try:
            await self.redis_client.xgroup_create(
                self.stream_key, self.consumer_group, id="0", mkstream=True
            )
            logger.info(f"Created consumer group {self.consumer_group} on {self.stream_key}")
        except ResponseError as e:
            if "BUSYGROUP" in str(e):
                pass # Group already exists
            else:
                logger.error(f"Error creating consumer group: {e}")
                
        self._is_running = True
        self._db_task = asyncio.create_task(self._db_archiver_loop())

    def _process_message(self, message_id, message_data):
        try:
            payload = json.loads(message_data[b"payload"].decode('utf-8'))
            
            symbol = payload["symbol"]
            exchange = payload.get("exchange", "UNKNOWN")
            price = (float(payload["bid_price"]) + float(payload["ask_price"])) / 2.0
            volume = float(payload["bid_volume"]) + float(payload["ask_volume"])
            
            # Standardize timestamp parsing
            ts_str = payload.get("timestamp", datetime.now(timezone.utc).isoformat() + "Z")
            dt = datetime.fromisoformat(ts_str.replace("Z", "+00:00"))
            ts_ms = int(dt.timestamp() * 1000)
            
            # 0. Buffer the raw tick for MarketTickDB Archival
            # Strip timezone to safely insert into Postgres Naive TIMESTAMP
            tick_data = {
                "symbol": symbol,
                "exchange": exchange,
                "bid_price": payload.get("bid_price", price),
                "ask_price": payload.get("ask_price", price),
                "bid_volume": payload.get("bid_volume", volume),
                "ask_volume": payload.get("ask_volume", volume),
                "timestamp": dt.replace(tzinfo=None)
            }
            self.tick_queue.append(tick_data)
            
            # 1. Process through the ultra-fast ring buffer aggregator
            closed_candles = aggregator.process_tick(symbol, exchange, price, volume, ts_ms)
            
            # 2. Buffer closed candles for DB bulk insertion
            if closed_candles:
                self.batch_queue.extend(closed_candles)
                # 2.1 Broadcast closed candles immediately to frontend via Pub/Sub
                pipeline = self.redis_client.pipeline()
                for c in closed_candles:
                    channel = f"ohlcv_data:{c['exchange']}:{c['symbol']}:{c['timeframe']}"
                    pipeline.publish(channel, json.dumps(c))
                # Execute asynchronously (fire-and-forget for broadcast)
                asyncio.create_task(pipeline.execute())
                
            # 3. Buffer XACK for this specific tick message
            self.pending_xacks.append(message_id)

        except Exception as e:
            logger.error(f"Error processing tick {message_id}: {e}")

    async def listen(self):
        logger.info("FeedListener started! Phase 1: Recovering un-acked messages (Zero Data Loss)...")
        # --- CRASH RECOVERY: Read pending messages first ---
        while self._is_running:
            try:
                pending_streams = await self.redis_client.xreadgroup(
                    self.consumer_group,
                    self.consumer_name,
                    {self.stream_key: "0"},
                    count=1000
                )
                if not pending_streams or not pending_streams[0][1]:
                    logger.info("✅ All pending messages recovered.")
                    break
                    
                for stream, messages in pending_streams:
                    for message_id, message_data in messages:
                        self._process_message(message_id, message_data)
                
                # Yield to the event loop so the DB archiver can run and XACK them
                await asyncio.sleep(0.5)
            except Exception as e:
                logger.error(f"Error recovering pending messages: {e}")
                await asyncio.sleep(1)

        logger.info("Phase 2: Listening for live streams via XREADGROUP > ...")
        while self._is_running:
            try:
                # Block for up to 1 second waiting for new messages (id=">")
                streams = await self.redis_client.xreadgroup(
                    self.consumer_group,
                    self.consumer_name,
                    {self.stream_key: ">"},
                    count=1000,
                    block=1000
                )
                
                if not streams:
                    continue
                    
                for stream, messages in streams:
                    for message_id, message_data in messages:
                        self._process_message(message_id, message_data)
            except Exception as e:
                logger.error(f"Redis stream read error: {e}")
                await asyncio.sleep(1)

    def _sync_bulk_insert(self, candles: list, ticks: list):
        """Runs synchronously in a separate thread to insert to TimescaleDB."""
        if not candles and not ticks:
            return True
            
        try:
            with SessionLocal() as db:
                if candles:
                    from decimal import Decimal
                    formatted_candles = []
                    for c in candles:
                        c_copy = c.copy()
                        c_copy['timestamp'] = datetime.fromtimestamp(c['timestamp'], timezone.utc)
                        # Strict financial types
                        c_copy['open'] = Decimal(str(c['open']))
                        c_copy['high'] = Decimal(str(c['high']))
                        c_copy['low'] = Decimal(str(c['low']))
                        c_copy['close'] = Decimal(str(c['close']))
                        c_copy['volume'] = Decimal(str(c['volume']))
                        
                        formatted_candles.append(c_copy)
                        
                    # Idempotent insert for OHLCV (Crash Recovery safe)
                    stmt = pg_insert(OHLCVDataDB).values(formatted_candles)
                    stmt = stmt.on_conflict_do_nothing(
                        index_elements=['timestamp', 'exchange', 'symbol', 'timeframe']
                    )
                    db.execute(stmt)
                    
                if ticks:
                    # Ticks get auto-incremented IDs, so they won't trigger PK conflicts directly, 
                    # but we use standard insert.
                    db.execute(pg_insert(MarketTickDB).values(ticks))
                    
                db.commit()
            return True
        except Exception as e:
            logger.error(f"Bulk insert failed: {e}")
            return False

    async def _db_archiver_loop(self):
        """
        Phase 3.4: Backpressured Database Archiver.
        Runs every 3 seconds to bulk insert ticks and closed candles, then sends XACKs.
        Guarantees At-Least-Once Delivery.
        """
        while self._is_running:
            await asyncio.sleep(3)
            
            # Snapshot the queues
            candles_to_insert = self.batch_queue[:]
            ticks_to_insert = self.tick_queue[:]
            xacks_to_send = self.pending_xacks[:]
            
            if not xacks_to_send:
                continue
                
            self.batch_queue.clear()
            self.tick_queue.clear()
            self.pending_xacks.clear()
            
            # Execute DB Insert in a thread to not block asyncio loop
            success = await asyncio.to_thread(self._sync_bulk_insert, candles_to_insert, ticks_to_insert)
            
            if success:
                # DB Commit Successful! Safe to XACK the ticks.
                try:
                    await self.redis_client.xack(self.stream_key, self.consumer_group, *xacks_to_send)
                    logger.debug(f"Archived {len(candles_to_insert)} candles, {len(ticks_to_insert)} ticks, and XACKed {len(xacks_to_send)} streams.")
                except Exception as e:
                    logger.error(f"Failed to send XACKs: {e}")
            else:
                # Insert failed! Re-queue them for the next cycle
                self.batch_queue = candles_to_insert + self.batch_queue
                self.tick_queue = ticks_to_insert + self.tick_queue
                self.pending_xacks = xacks_to_send + self.pending_xacks

    async def close(self):
        self._is_running = False
        if self._db_task:
            self._db_task.cancel()
        if self.redis_client:
            await self.redis_client.close()
            
# Standalone execution
if __name__ == "__main__":
    async def main():
        listener = FeedListener()
        await listener.connect()
        await listener.listen()
        
    asyncio.run(main())
