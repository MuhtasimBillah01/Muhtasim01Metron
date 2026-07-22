import logging
import asyncio
from typing import List, Dict, Any
from infra.databases.clickhouse_client import ClickHouseManager

logger = logging.getLogger(__name__)

class ClickHouseWriter:
    """
    Consumes parsed batches from StreamRouter and writes to ClickHouse.
    Implements proper RAM management via batching and offloads IO to thread pool.
    """
    def __init__(self, db_manager: ClickHouseManager):
        self.db = db_manager

    async def write_ticks(self, ticks: List[Dict[str, Any]]):
        if not ticks:
            return
        
        # Format for clickhouse-connect: list of tuples
        # Proper Data Structure for maximum ingestion speed
        data = [
            (
                t['timestamp'], 
                t['symbol'], 
                float(t['price']), 
                float(t['qty']), 
                int(t['is_buyer_maker']), 
                int(t.get('liquidation_flag', 0))
            ) for t in ticks
        ]
        
        columns = ['timestamp', 'symbol', 'price', 'qty', 'is_buyer_maker', 'liquidation_flag']
        
        # Run sync insert in thread pool to not block asyncio event loop
        loop = asyncio.get_running_loop()
        await loop.run_in_executor(None, self.db.insert_batch, 'trade_ticks', data, columns)
        logger.debug(f"Inserted {len(ticks)} ticks into ClickHouse.")

    async def write_orderbook(self, orderbooks: List[Dict[str, Any]]):
        if not orderbooks:
            return
        
        data = [
            (
                ob['timestamp'], 
                ob['symbol'], 
                float(ob['best_bid_price']), 
                float(ob['best_bid_qty']), 
                float(ob['best_ask_price']), 
                float(ob['best_ask_qty']), 
                float(ob['orderbook_imbalance'])
            ) for ob in orderbooks
        ]
        
        columns = ['timestamp', 'symbol', 'best_bid_price', 'best_bid_qty', 'best_ask_price', 'best_ask_qty', 'orderbook_imbalance']
        
        loop = asyncio.get_running_loop()
        await loop.run_in_executor(None, self.db.insert_batch, 'orderbook_data', data, columns)
        logger.debug(f"Inserted {len(orderbooks)} orderbook snapshots into ClickHouse.")
