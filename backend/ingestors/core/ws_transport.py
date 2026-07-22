import asyncio
import logging
import websockets
from typing import Callable, Awaitable
from ingestors.core.interfaces import BaseTransport

logger = logging.getLogger(__name__)

class WSTransport(BaseTransport):
    """
    Robust WebSocket Transport Layer with Circuit Breaker, Exponential Backoff, and Ping/Pong.
    """
    def __init__(self, name: str, ping_interval: float = 20.0, ping_timeout: float = 10.0):
        self.name = name
        self.ws: websockets.WebSocketClientProtocol | None = None
        self.ping_interval = ping_interval
        self.ping_timeout = ping_timeout
        self.reconnect_delay = 1.0
        self.max_reconnect_delay = 60.0
        self._is_running = False

    async def connect(self, uri: str) -> None:
        """Connects to the WebSocket."""
        try:
            self.ws = await websockets.connect(
                uri,
                ping_interval=self.ping_interval,
                ping_timeout=self.ping_timeout,
                origin="https://www.tradingview.com",
                extra_headers={
                    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                }
            )
            self.reconnect_delay = 1.0
            logger.info(f"[{self.name}] Transport Layer connected to {uri}")
        except Exception as e:
            logger.error(f"[{self.name}] Failed to connect: {e}")
            raise e

    async def disconnect(self) -> None:
        """Disconnects cleanly."""
        self._is_running = False
        if self.ws:
            await self.ws.close()
            logger.info(f"[{self.name}] Transport Layer disconnected.")

    async def send(self, message: str | bytes) -> None:
        """Sends a raw message to the WebSocket."""
        if self.ws and self.ws.open:
            await self.ws.send(message)
            logger.debug(f"[{self.name}] Sent: {message}")
        else:
            logger.error(f"[{self.name}] Cannot send message, WebSocket is not open.")

    async def listen(self, uri: str, callback: Callable[[str | bytes], Awaitable[None]]) -> None:
        """
        Main listen loop with exponential backoff and robust error handling.
        """
        self._is_running = True
        while self._is_running:
            try:
                await self.connect(uri)
                async for message in self.ws:
                    await callback(message)
            except websockets.ConnectionClosed:
                logger.warning(f"[{self.name}] Connection closed unexpectedly.")
            except Exception as e:
                # Custom exception from adapter will bubble up here and we can log it
                if "protocol changed" in str(e).lower():
                    # This handles L2.5 protocol change alert bubbled up from adapter
                    logger.critical(f"CRITICAL ALERT: Could not connect TradingView (owanda) due to protocol changed. Please update your protocol. Details: {e}")
                    # Stop reconnecting if protocol is broken
                    self._is_running = False
                    break
                logger.error(f"[{self.name}] Listen error: {e}")
            finally:
                if self._is_running:
                    # Exponential Backoff before reconnecting
                    logger.info(f"[{self.name}] Reconnecting in {self.reconnect_delay} seconds...")
                    await asyncio.sleep(self.reconnect_delay)
                    self.reconnect_delay = min(self.reconnect_delay * 2, self.max_reconnect_delay)
