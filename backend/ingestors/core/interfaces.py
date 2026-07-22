from abc import ABC, abstractmethod
from typing import Callable, Awaitable, Any, Optional

class BaseTransport(ABC):
    """
    Layer 2: Network Transport Abstract Base Class.
    Handles Raw Network Byte transfer only. Does not know about payload structure.
    """
    
    @abstractmethod
    async def connect(self, uri: str) -> None:
        """Connect to the WebSocket URI."""
        pass

    @abstractmethod
    async def disconnect(self) -> None:
        """Cleanly close the connection."""
        pass

    @abstractmethod
    async def send(self, message: str | bytes) -> None:
        """Send a raw message."""
        pass

    @abstractmethod
    async def listen(self, callback: Callable[[str | bytes], Awaitable[None]]) -> None:
        """
        Listen for incoming messages and trigger the async callback.
        Must handle its own reconnection or throw specific exceptions.
        """
        pass

class BaseAdapter(ABC):
    """
    Layer 2: Protocol Adapter Abstract Base Class.
    Parses and builds messages for a specific provider (e.g. TradingView).
    """
    
    @abstractmethod
    def build_auth_payload(self) -> str | bytes:
        """Generates the authentication payload."""
        pass

    @abstractmethod
    def build_subscribe_payload(self, symbol: str) -> str | bytes:
        """Generates the subscription payload for a symbol."""
        pass

    @abstractmethod
    def parse_message(self, raw_message: str | bytes) -> list[Any]:
        """
        Parses a raw message into a generic list of events/ticks.
        Should raise a custom Exception if the protocol mismatch is detected.
        """
        pass
