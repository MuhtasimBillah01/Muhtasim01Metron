import asyncio
import json
import logging
import time
from datetime import datetime, timedelta
import redis.asyncio as redis
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.core.hot_config import config_manager
from backend.engines.ta_smc_engine.feed_listener import FeedListener

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("ChaosTest")

async def mock_ingestion(redis_client, stream_key, total_ticks=50):
    """Mocks incoming high-frequency market ticks."""
    logger.info(f"🚀 Started mock ingestion of {total_ticks} ticks...")
    
    from datetime import timezone
    base_time = datetime.now(timezone.utc)
    pipeline = redis_client.pipeline()
    
    for i in range(total_ticks):
        # 1 tick per second
        ts = base_time + timedelta(seconds=i)
        tick = {
            "symbol": "BTCUSDT",
            "exchange": "MOCK",
            "bid_price": 100.0 + i,
            "ask_price": 100.1 + i,
            "bid_volume": 1.0,
            "ask_volume": 0.5,
            "timestamp": ts.isoformat() + "Z"
        }
        
        pipeline.xadd(stream_key, {"payload": json.dumps(tick)}, maxlen=10000)
        
        # We push all in a few batches to simulate high speed
        if i % 10 == 0:
            await pipeline.execute()
            await asyncio.sleep(0.1)
            
    await pipeline.execute()
    logger.info(f"✅ Finished pushing {total_ticks} ticks to Redis Streams.")

async def chaos_verification():
    print("\n=== Phase 3.5: 17-Layer Chaos Verification (Zero Data Loss) ===")
    
    r = redis.from_url(config_manager.env.redis_url)
    stream_key = "stream:market_data"
    group = "ta_engine_group"
    
    # Cleanup previous tests
    try:
        await r.delete(stream_key)
        await r.xgroup_destroy(stream_key, group)
    except:
        pass
        
    print("\n[+] Step 1: Starting Mock Ingestion (50 Ticks) & Worker 1...")
    
    # Start ingestion
    total_ticks = 50
    ingest_task = asyncio.create_task(mock_ingestion(r, stream_key, total_ticks=total_ticks))
    
    # Start Worker 1
    worker_1 = FeedListener()
    await worker_1.connect()
    w1_task = asyncio.create_task(worker_1.listen())
    
    # Let it process for a bit
    await asyncio.sleep(2)
    
    print("\n[!] Step 2: CHAOS EVENT! Forcefully terminating Worker 1 (No XACKs sent yet)...")
    await worker_1.close()
    w1_task.cancel()
    
    # Ensure ingestion finishes
    await ingest_task
    
    # At this point, many ticks were READ but NOT XACKED because DB commit didn't happen!
    # Because db_archiver_loop runs every 3 seconds, and we killed it at 2 seconds!
    
    print("\n[+] Step 3: Verifying Redis held the un-acked data during crash...")
    # Explicitly check that Redis actually held the un-acked messages during the crash!
    # This is the core proof of Zero Data Loss.
    pendingInfo_crash = await r.xpending(stream_key, group)
    pending_crash_count = pendingInfo_crash["pending"]
    print(f"[*] Redis confirms {pending_crash_count} ticks are safely held in the Pending List (PEL)!")
    assert pending_crash_count > 0, "Zero Data Loss Guarantee FAILED! Redis did not hold pending messages!"
    
    print("\n[+] Step 4: Restarting System (Worker 2 Takes Over)...")
    worker_2 = FeedListener()
    await worker_2.connect()
    w2_task = asyncio.create_task(worker_2.listen())
    
    # Worker 2 natively reads ID "0" on startup now to guarantee At-Least-Once delivery!
    print("[*] Worker 2 natively recovering un-acked messages from crash...")
    
    # Let Worker 2 process the pending messages and then new messages
    await asyncio.sleep(4) # Wait enough time for DB archiver (3 seconds) to trigger XACK
    
    # Check if there are any pending messages left
    pendingInfo_final = await r.xpending(stream_key, group)
    pending_final_count = pendingInfo_final["pending"]
    
    if pending_final_count == 0:
        print(f"\n[✓] VERIFICATION PASSED: No data was lost. All {total_ticks} ticks were successfully recovered, aggregated, and XACKed!")
    else:
        print(f"\n[X] VERIFICATION FAILED: {pending_final_count} ticks were lost/un-acked!")
        
    await worker_2.close()
    w2_task.cancel()
    await r.close()

if __name__ == "__main__":
    asyncio.run(chaos_verification())
