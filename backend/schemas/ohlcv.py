from pydantic import BaseModel, Field, validator
from datetime import datetime
from typing import Literal
from decimal import Decimal

Timeframe = Literal["1m", "5m", "15m", "30m", "1h", "4h", "1d"]

class OHLCVCandle(BaseModel):
    """
    Immutable Pydantic schema for High-Frequency OHLCV data.
    Uses Decimal for absolute financial precision and tracks tick_count to monitor volume velocity.
    """
    symbol: str = Field(..., description="Trading pair symbol, e.g., BTCUSDT")
    exchange: str = Field(..., description="Source of the data")
    timeframe: Timeframe = Field(..., description="The timeframe of the candle")
    timestamp: datetime = Field(..., description="UTC Timestamp of the start of the candle")
    
    # Financial parameters with strict precision
    open: Decimal = Field(..., gt=0, description="Opening price")
    high: Decimal = Field(..., gt=0, description="Highest price")
    low: Decimal = Field(..., gt=0, description="Lowest price")
    close: Decimal = Field(..., gt=0, description="Closing price")
    volume: Decimal = Field(default=Decimal("0.0"), ge=0, description="Total traded volume")
    
    # Advanced metrics
    ticks_count: int = Field(default=0, ge=0, description="Number of individual trades (ticks) in this candle")
    is_closed: bool = Field(default=False, description="True if the candle is fully finalized")

    @validator("high")
    def validate_high(cls, v, values):
        if "open" in values and v < values["open"]:
            raise ValueError("High cannot be less than Open")
        return v
        
    @validator("low")
    def validate_low(cls, v, values):
        if "high" in values and v > values["high"]:
            raise ValueError("Low cannot be greater than High")
        if "open" in values and v > values["open"]:
            raise ValueError("Low cannot be greater than Open")
        return v

    class Config:
        json_encoders = {
            Decimal: str # Ensures JSON serialization sends strings for JS float safety in Frontend
        }
