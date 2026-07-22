from abc import ABC, abstractmethod
import asyncio
import time
import logging
from ingestors.buffer import layer_2_buffer

logger = logging.getLogger(__name__)

class BaseIngestor(ABC):
    """
    Layer 1: Edge Connection Abstract Base Class.
    All ingestors MUST inherit from this to ensure 100% modularity.
    """
    def __init__(self, name: str):
        self.name = name
        self.is_connected = False
        self.reconnect_delay = 1.0 # Exponential backoff starting at 1s
        self.max_reconnect_delay = 60.0

    @abstractmethod
    async def connect(self):
        """Establish connection to the broker (WebSocket/API)."""
        pass

    @abstractmethod
    async def disconnect(self):
        """Cleanly disconnect."""
        pass

    @abstractmethod
    async def stream_data(self):
        """The main loop for fetching/listening to data."""
        pass

    def push_to_buffer(self, raw_data: dict):
        """
        Pushes raw data to Layer 2 buffer.
        Appends metadata like ingestor name and exact ingress timestamp.
        """
        packet = {
            "source": self.name,
            "ingress_timestamp": time.time(),
            "raw_payload": raw_data
        }
        layer_2_buffer.push(packet)

    async def run_with_circuit_breaker(self):
        """
        Runs the stream with an Auto-Healing Circuit Breaker.
        If it crashes, it automatically backs off and reconnects without killing the system.
        """
        while True:
            try:
                logger.info(f"[{self.name}] Attempting connection...")
                await self.connect()
                self.is_connected = True
                self.reconnect_delay = 1.0 # Reset backoff
                logger.info(f"[{self.name}] Connected successfully. Starting stream.")
                
                await self.stream_data()
                
            except Exception as e:
                self.is_connected = False
                logger.error(f"[{self.name}] Connection lost/Error: {e}")
                
                # Exponential backoff
                await asyncio.sleep(self.reconnect_delay)
                self.reconnect_delay = min(self.reconnect_delay * 2, self.max_reconnect_delay)
                logger.warning(f"[{self.name}] Reconnecting in {self.reconnect_delay} seconds...")
            finally:
                await self.disconnect()
