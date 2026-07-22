import logging
import asyncio
import os
import json
from datetime import datetime, timezone

logger = logging.getLogger(__name__)

class Layer9ArchivalDB:
    """
    Layer 9: Timeseries Archival DB Interface.
    In a production HFT system, this pushes to ClickHouse or InfluxDB.
    For local robustness without heavy DBs, we batch data into memory 
    and periodically flush to chunked local files (which Layer 11 will later ZIP/Parquet).
    """
    
    def __init__(self, batch_size=1000):
        self.batch_size = batch_size
        self.buffer = []
        self.storage_dir = os.path.join(os.getcwd(), "data_vault", "raw")
        
        if not os.path.exists(self.storage_dir):
            os.makedirs(self.storage_dir)
            
    async def save(self, event: dict):
        """Buffer events and flush to disk in batches to prevent IO blocking."""
        self.buffer.append(event)
        
        if len(self.buffer) >= self.batch_size:
            await self.flush()
            
    async def flush(self):
        """Asynchronously flush memory buffer to disk."""
        if not self.buffer:
            return
            
        data_to_write = self.buffer.copy()
        self.buffer.clear()
        
        # We run the file IO in a separate thread so we don't block the async event loop
        await asyncio.to_thread(self._write_to_disk, data_to_write)
        
    def _write_to_disk(self, data: list):
        """Blocking disk IO function to be run in a thread pool."""
        try:
            # Create a file named with the current UTC timestamp hour to chunk data
            current_hour = datetime.now(timezone.utc).strftime("%Y-%m-%d_%H")
            filename = os.path.join(self.storage_dir, f"market_data_{current_hour}.jsonl")
            
            with open(filename, "a", encoding="utf-8") as f:
                for row in data:
                    f.write(json.dumps(row) + "\n")
                    
            # logger.debug(f"Flushed {len(data)} records to DB (Disk Archive)")
        except Exception as e:
            logger.error(f"Failed to write to Archival DB: {e}")

# Global Instance
archival_db = Layer9ArchivalDB(batch_size=5000) # Flush every 5000 ticks
