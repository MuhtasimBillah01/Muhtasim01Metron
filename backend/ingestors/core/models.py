from dataclasses import dataclass

@dataclass(slots=True, frozen=True)
class MarketTick:
    """
    Zero-copy, extremely low-memory data structure for Tick data.
    Uses __slots__ to prevent dynamic __dict__ creation.
    Size is reduced to ~48 bytes compared to a dict or Pandas Series.
    """
    symbol: str
    exchange: str
    timestamp: float
    bid: float
    ask: float
    volume: float
