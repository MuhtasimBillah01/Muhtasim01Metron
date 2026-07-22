import asyncio
import logging
from backend.core.hot_config import config_manager
from backend.ingestion.crypto.binance_ws import BinanceStreamer
from backend.ingestion.forex.oanda_stream import OandaStreamer
from backend.ingestion.forex.mt5_bridge import MT5Streamer
from backend.processor.batch_manager import batch_manager
from backend.processor.stream_router import router

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("Phase2Verification")

async def verify_system():
    logger.info("=== STARTING PHASE 2 END-TO-END VERIFICATION ===")
    
    # 1. Hot Config & Redis
    logger.info("1. Verifying Hot Config & Redis Pub/Sub...")
    await config_manager.start_hot_reloader()
    
    # 2. Setup Router
    logger.info("2. Verifying Stream Router connections (Redis + Kafka)...")
    await router.connect()

    # 3. Setup Batch Manager
    logger.info("3. Verifying Batch Manager (Polars + GC profiling)...")
    await batch_manager.start()

    # 4. Start Streamers (Crypto & Forex)
    logger.info("4. Starting Streamers (Circuit Breakers Active)...")
    binance = BinanceStreamer()
    oanda = OandaStreamer()
    mt5 = MT5Streamer()

    # Run for 15 seconds to verify ingestion, batching, and routing works
    logger.info("Running streams for 15 seconds to collect real data...")
    stream_tasks = [
        asyncio.create_task(binance.run()),
        asyncio.create_task(oanda.run()),
        asyncio.create_task(mt5.run())
    ]

    await asyncio.sleep(15)

    # 5. Initiate Graceful Shutdown
    logger.info("5. Verifying Graceful Shutdown & Dead Letter Queues...")
    await binance.graceful_shutdown()
    await oanda.graceful_shutdown()
    await mt5.graceful_shutdown()

    # Cancel streamer tasks
    for task in stream_tasks:
        task.cancel()

    await batch_manager.stop()
    await router.close()
    await config_manager.stop()

    logger.info("=== VERIFICATION COMPLETE ===")
    logger.info("Check logs for 'Mock Routed bulk batch to Kafka' to confirm Polars batching.")
    logger.info("Check logs for 'DLQ push' to confirm resiliency on failed parses.")

if __name__ == "__main__":
    try:
        asyncio.run(verify_system())
    except KeyboardInterrupt:
        logger.info("Verification manually interrupted.")
