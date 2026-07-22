import asyncio
import json
import logging
from datetime import datetime
import aiohttp
from pydantic import ValidationError

from ingestion.base_streamer import BaseStreamer
from ingestion.models import MarketTick
from core.hot_config import config_manager
from core.container import AppContainer
from processor.batch_manager import BatchManager

logger = logging.getLogger("OandaStreamer")

class OandaStreamer(BaseStreamer):
    def __init__(self):
        super().__init__(exchange_name="oanda")
        self.session = None
        self.response = None
        
        self.account_id = config_manager.env.oanda_account_id
        self.token = config_manager.env.oanda_api_token
        
        # Determine if we should run in Fallback Mode (MT5 overrides)
        self.is_fallback_mode = not self.token

    def _get_stream_url(self) -> str:
        base_url = self.config.base_url_stream or "https://stream-fxpractice.oanda.com/v3"
        pairs = self.config.active_pairs
        if not pairs:
            raise ValueError("No active pairs configured for Oanda.")
        
        instruments = "%2C".join(pairs)
        return f"{base_url}/accounts/{self.account_id}/pricing/stream?instruments={instruments}"

    async def connect(self):
        if self.is_fallback_mode:
            logger.warning("Oanda API Token not found in .env. Running in Fallback Mode. Will not connect to Oanda.")
            return

        url = self._get_stream_url()
        headers = {
            "Authorization": f"Bearer {self.token}",
            "Accept-Datetime-Format": "RFC3339"
        }
        
        logger.info(f"Connecting to Oanda Stream: {url}")
        self.session = aiohttp.ClientSession(headers=headers)
        self.response = await self.session.get(url)
        self.response.raise_for_status()
        logger.info("Successfully connected to Oanda Stream.")

    async def stream(self):
        if self.is_fallback_mode:
            # Fallback mode simulates a running stream but doesn't do anything.
            # Real data will come from MT5.
            while self.is_running:
                await asyncio.sleep(60)
            return

        if not self.response:
            return

        async for line in self.response.content:
            if not line:
                continue
            try:
                data = json.loads(line)
                
                if data.get("type") != "PRICE":
                    continue # Ignore heartbeats and other events
                
                # Oanda price object structure:
                # { "type": "PRICE", "instrument": "EUR_USD", "time": "...", "bids": [{"price": "1.1"}], "asks": [{"price": "1.1"}] }
                
                bid = float(data["bids"][0]["price"])
                ask = float(data["asks"][0]["price"])
                
                tick = MarketTick(
                    symbol=data["instrument"].replace("_", ""),
                    exchange="oanda",
                    bid_price=bid,
                    ask_price=ask,
                    timestamp=datetime.fromisoformat(data["time"].replace("Z", "+00:00"))
                )
                
                # Route this to the BatchManager / StreamRouter
                batch_manager = AppContainer.resolve(BatchManager)
                await batch_manager.add_tick(tick)
                logger.debug(f"Routed Oanda Tick: {tick.symbol} Mid={tick.mid_price}")
                
            except ValidationError as ve:
                self.push_to_dlq(line, f"Validation Error: {ve}")
            except KeyError as ke:
                self.push_to_dlq(line, f"Missing Key Error: {ke}")
            except Exception as e:
                self.push_to_dlq(line, f"Parsing Error: {e}")

    async def close(self):
        if self.response:
            self.response.close()
        if self.session:
            await self.session.close()
        logger.info("Oanda Stream connection closed.")
