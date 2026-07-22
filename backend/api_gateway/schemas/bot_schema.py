from pydantic import BaseModel, Field
from typing import Optional, Dict, Any

class EMAConfig(BaseModel):
    enabled: bool = False
    fast: int = 9
    slow: int = 21

class BollingerConfig(BaseModel):
    enabled: bool = False
    period: int = 20
    stdDev: float = 2.0

class SMCConfig(BaseModel):
    enabled: bool = False
    volumeThreshold: float = 1.5
    lookback: int = 20

class IndicatorSchema(BaseModel):
    ema: EMAConfig = EMAConfig()
    bollinger: BollingerConfig = BollingerConfig()
    smc: SMCConfig = SMCConfig()

class StrategySchema(BaseModel):
    leverage: int = Field(default=10, ge=1, le=125)
    marginMode: str = Field(default="cross")

class RiskSchema(BaseModel):
    riskPerTrade: float = Field(default=1.0, gt=0)
    stopLoss: float = Field(default=2.0, gt=0)
    takeProfit: float = Field(default=4.0, gt=0)

class MTFConfig(BaseModel):
    startTime: Optional[str] = None
    endTime: Optional[str] = None
    interval: int = 1

class BotConfigCreate(BaseModel):
    symbol: str
    marketType: str = "crypto"
    exchange: str = "binance"
    tradingMode: str = "spot"
    tradingEnvironment: str = "paper"
    
    strategyConfig: StrategySchema = StrategySchema()
    riskConfig: RiskSchema = RiskSchema()
    indicatorConfig: IndicatorSchema = IndicatorSchema()
    mtfConfig: MTFConfig = MTFConfig()

class BotConfigResponse(BotConfigCreate):
    id: int
    name: str
    status: str
    
    class Config:
        from_attributes = True
