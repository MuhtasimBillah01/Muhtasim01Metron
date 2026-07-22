from pydantic import BaseModel, Field
from datetime import datetime, timezone
from typing import Literal

class MarketTick(BaseModel):
    """
    Standardized strictly typed Market Tick model for all streams.
    Using Pydantic V2 for fastest rust-based validation.
    """
    symbol: str = Field(..., description="Trading pair symbol, e.g. BTCUSDT, EUR_USD")
    exchange: Literal["binance", "oanda", "mt5"] = Field(..., description="Source of the data")
    bid_price: float = Field(..., gt=0, description="Highest price a buyer will pay")
    ask_price: float = Field(..., gt=0, description="Lowest price a seller will accept")
    bid_volume: float = Field(default=0.0, ge=0)
    ask_volume: float = Field(default=0.0, ge=0)
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), description="UTC Timestamp of the tick")

    @property
    def mid_price(self) -> float:
        return (self.bid_price + self.ask_price) / 2.0
