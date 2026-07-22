from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional

class IMessageBroker(ABC):
    """
    Abstract Base Class for Message Brokers (Layer 5).
    Guarantees 1000% Modularity so we can swap Kafka for Pulsar/Redpanda later.
    """
    @abstractmethod
    def produce(self, topic: str, value: Dict[str, Any], key: Optional[str] = None) -> None:
        pass

    @abstractmethod
    def flush(self) -> None:
        pass

class IDatabaseWriter(ABC):
    """
    Abstract Base Class for Database Writers (Layer 6).
    """
    @abstractmethod
    async def write_ticks(self, ticks: List[Dict[str, Any]]) -> None:
        pass

    @abstractmethod
    async def write_ohlcv(self, candles: List[Dict[str, Any]]) -> None:
        pass
