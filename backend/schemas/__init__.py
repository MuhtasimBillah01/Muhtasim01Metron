from pydantic import BaseModel
from typing import Optional

# Authentication
class LoginRequest(BaseModel):
    pin: str

# API Keys
class ApiKeyCreate(BaseModel):
    platform: str
    api_key: str
    api_secret: str
    account_id: Optional[str] = None
    server: Optional[str] = None

# Market Data
class DataSubscribeRequest(BaseModel):
    market: str
    symbol: str
    timeframe: str = "1h"

class MarketSymbolResponse(BaseModel):
    exchange: str
    symbol: str
    name: Optional[str] = None
    market_type: str
    mode: str

    class Config:
        from_attributes = True
