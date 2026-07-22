import asyncio
import logging
import MetaTrader5 as mt5
from ingestors.base_ingestor import BaseIngestor
import os

logger = logging.getLogger(__name__)

class MT5Ingestor(BaseIngestor):
    def __init__(self, symbols: list):
        super().__init__(name="MT5")
        self.symbols = symbols
        self.account = os.getenv("MT5_ACCOUNT")
        self.password = os.getenv("MT5_PASSWORD")
        self.server = os.getenv("MT5_SERVER")

    async def connect(self):
        # MT5 operations are blocking C-level calls, but we run them in an async wrapper
        # For true non-blocking, we could use concurrent.futures ThreadPoolExecutor
        if not mt5.initialize():
            raise Exception("MT5 initialization failed")
            
        if self.account and self.password and self.server:
            authorized = mt5.login(int(self.account), password=self.password, server=self.server)
            if not authorized:
                raise Exception(f"MT5 login failed for account {self.account}")
        
        # Subscribe to ticks for symbols
        for sym in self.symbols:
            if not mt5.symbol_select(sym, True):
                logger.error(f"Failed to select symbol {sym} in MT5")

    async def disconnect(self):
        mt5.shutdown()

    async def stream_data(self):
        """
        MT5 doesn't have a true native websocket for Python.
        We have to poll `mt5.symbol_info_tick` very fast.
        To not block the async event loop, we use asyncio.sleep.
        """
        while self.is_connected:
            for sym in self.symbols:
                # 1. Fetch Tick (Time & Sales equivalent)
                tick = mt5.symbol_info_tick(sym)
                if tick:
                    tick_dict = tick._asdict()
                    tick_dict['type'] = 'tick'
                    tick_dict['symbol'] = sym
                    self.push_to_buffer(tick_dict)
                    
                # 2. Fetch L2 Book (Market Depth)
                book = mt5.market_book_get(sym)
                if book:
                    # book is a tuple of BookInfo objects
                    book_data = [b._asdict() for b in book]
                    depth_dict = {'type': 'depth', 'symbol': sym, 'book': book_data}
                    self.push_to_buffer(depth_dict)
            
            # Poll at ~10ms intervals (100 Hz per symbol)
            # This is high frequency polling but yields to event loop.
            await asyncio.sleep(0.01)
