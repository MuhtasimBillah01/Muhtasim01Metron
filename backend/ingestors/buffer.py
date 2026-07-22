import collections
import asyncio
import logging

logger = logging.getLogger(__name__)

class RawIngestionBuffer:
    """
    Layer 2: Raw Ingestion Buffer.
    Uses a highly memory-efficient deque with a fixed maxlen to guarantee NO RAM leaks.
    If the consumer (Layer 3) is too slow, oldest ticks are dropped to prevent memory OOM,
    but we keep the buffer large enough (e.g., 500,000 ticks).
    """
    _instance = None

    def __new__(cls, max_size=500000):
        if cls._instance is None:
            cls._instance = super(RawIngestionBuffer, cls).__new__(cls)
            # Memory safe ring buffer
            cls._instance.buffer = collections.deque(maxlen=max_size)
            # Asyncio Event to notify consumers when new data arrives
            cls._instance.new_data_event = asyncio.Event()
        return cls._instance

    def push(self, data: dict):
        """Push raw data from Layer 1 to Layer 2 Buffer."""
        self.buffer.append(data)
        self.new_data_event.set()

    async def get_all(self):
        """Retrieve all currently buffered data and clear it instantly to free RAM."""
        await self.new_data_event.wait()
        
        # Atomically pop all elements
        batch = []
        while self.buffer:
            batch.append(self.buffer.popleft())
            
        self.new_data_event.clear()
        return batch

    def get_size(self):
        return len(self.buffer)

# Global Singleton Buffer
layer_2_buffer = RawIngestionBuffer()
