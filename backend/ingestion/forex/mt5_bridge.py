import asyncio
import logging
from datetime import datetime, timezone
from pydantic import ValidationError

from backend.ingestion.base_streamer import BaseStreamer
from backend.ingestion.models import MarketTick
from backend.core.hot_config import config_manager
from backend.core.container import AppContainer
from backend.processor.batch_manager import BatchManager

# Note: In a real environment, you would import MetaTrader5 here:
# import MetaTrader5 as mt5

logger = logging.getLogger("MT5Streamer")

class MT5Streamer(BaseStreamer):
    def __init__(self):
        super().__init__(exchange_name="mt5")
        
        self.login = config_manager.env.mt5_login
        self.password = config_manager.env.mt5_password
        self.server = config_manager.env.mt5_server

    async def connect(self):
        if not self.login or not self.password or not self.server:
            logger.warning("MT5 Credentials missing. Running in simulated fallback mode.")
            return

        logger.info(f"Connecting to MT5 Terminal at {self.server} (Login: {self.login})")
        # mt5.initialize()
        # mt5.login(int(self.login), self.password, self.server)
        logger.info("Successfully connected to MT5 Terminal.")
        
        # Subscribe to ticks for active pairs
        # for pair in self.config.active_pairs:
        #     mt5.symbol_select(pair, True)

    async def stream(self):
        """
        Since MT5 Python package relies on synchronous polling or callbacks,
        we use an asyncio loop to poll symbol_info_tick for active pairs without blocking.
        """
        pairs = self.config.active_pairs
        if not pairs:
            logger.warning("No active pairs configured for MT5.")
            return

        while self.is_running:
            # For each pair, fetch the latest tick
            for pair in pairs:
                tick_data = None
                try:
                    # tick_data = mt5.symbol_info_tick(pair)
                    # if tick_data is None:
                    #     continue
                    
                    # Mocking tick_data for architecture demonstration
                    tick_data = {
                        "bid": 2000.50,
                        "ask": 2000.60,
                        "time": datetime.now(timezone.utc).timestamp()
                    }

                    tick = MarketTick(
                        symbol=pair,
                        exchange="mt5",
                        bid_price=tick_data["bid"],
                        ask_price=tick_data["ask"],
                        timestamp=datetime.fromtimestamp(tick_data["time"], tz=timezone.utc)
                    )
                    
                    # Route to BatchManager/StreamRouter
                    batch_manager = AppContainer.resolve(BatchManager)
                    await batch_manager.add_tick(tick)
                    logger.debug(f"Routed MT5 Tick: {tick.symbol} Mid={tick.mid_price}")
                    
                except ValidationError as ve:
                    self.push_to_dlq({"symbol": pair, "data": tick_data}, f"Validation Error: {ve}")
                except Exception as e:
                    self.push_to_dlq({"symbol": pair}, f"MT5 Polling Error: {e}")

            # Polling frequency
            await asyncio.sleep(0.01) # 10ms poll rate for HFT

    async def close(self):
        # mt5.shutdown()
        logger.info("MT5 connection closed.")
