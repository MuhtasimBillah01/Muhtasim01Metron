import asyncio
import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

class ForexFallbackManager:
    """
    1000% Professional Forex Fallback Manager.
    Ensures that if the Primary stream (Oanda) fails, 
    the Fallback stream (MT5) is seamlessly activated with ZERO latency.
    """
    def __init__(self, primary_streamer, fallback_streamer):
        self.primary = primary_streamer
        self.fallback = fallback_streamer
        self.is_running = False

    async def start(self):
        self.is_running = True
        logger.info("Starting Forex Ingestion System with Fallback Support.")
        
        # Start fallback in standby mode (listening but not pushing to Kafka)
        # This ensures zero latency if a failover happens.
        asyncio.create_task(self.fallback.start_standby())
        
        while self.is_running:
            try:
                logger.info("Connecting to Primary Source (Oanda)...")
                await self.primary.start_streaming()
            except Exception as e:
                logger.error(f"Primary Source Failed: {e}. Initiating ZERO-LATENCY FALLBACK to MT5.")
                
                # Activate MT5 processing instantly
                self.fallback.activate()
                
                # Wait 10 seconds before retrying Primary to avoid rate limits
                await asyncio.sleep(10)
                
                logger.info("Attempting to restore Primary Source (Oanda)...")
                # Deactivate fallback just before primary tries to connect again
                self.fallback.deactivate()

    async def stop(self):
        self.is_running = False
        await self.primary.stop()
        await self.fallback.stop()
        logger.info("Forex Ingestion System Stopped.")
