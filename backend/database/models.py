from sqlmodel import SQLModel, Field, UniqueConstraint
from sqlalchemy import Column, Numeric, Integer
from datetime import datetime, timezone
from typing import Optional
from decimal import Decimal

class MarketTickDB(SQLModel, table=True):
    """
    SQLModel table definition for Market Tick Data.
    This exactly maps to the Pydantic validation schema in backend.ingestion.models.MarketTick
    ensuring 100% parity between streaming data and persistent storage.
    """
    __tablename__ = "market_ticks"

    id: Optional[int] = Field(default=None, sa_column=Column(Integer, primary_key=True, autoincrement=True))
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), primary_key=True, index=True)
    symbol: str = Field(index=True, description="Trading pair symbol")
    exchange: str = Field(index=True, description="Source of the data")
    
    # Financial data
    bid_price: float = Field(nullable=False)
    ask_price: float = Field(nullable=False)
    bid_volume: float = Field(default=0.0)
    ask_volume: float = Field(default=0.0)

class OHLCVDataDB(SQLModel, table=True):
    """
    SQLModel table definition for OHLCV Time-Series Data.
    Designed for TimescaleDB Hypertables to ensure ultra-fast historical querying.
    Maintains 100% strict parity with backend.schemas.ohlcv.OHLCVCandle.
    """
    __tablename__ = "ohlcv_data"

    id: Optional[int] = Field(default=None, sa_column=Column(Integer, primary_key=True, autoincrement=True))
    timestamp: datetime = Field(primary_key=True, index=True, description="UTC start time of the candle")
    exchange: str = Field(index=True, description="Source of the data")
    symbol: str = Field(index=True, description="Trading pair symbol")
    timeframe: str = Field(index=True, description="Candle timeframe e.g. 1m, 1h")
    
    # Financial data (Numeric(20, 8) ensures strict precision in DB without floating-point errors)
    open: Decimal = Field(sa_column=Column(Numeric(20, 8), nullable=False))
    high: Decimal = Field(sa_column=Column(Numeric(20, 8), nullable=False))
    low: Decimal = Field(sa_column=Column(Numeric(20, 8), nullable=False))
    close: Decimal = Field(sa_column=Column(Numeric(20, 8), nullable=False))
    volume: Decimal = Field(sa_column=Column(Numeric(20, 8), nullable=False, default=Decimal('0')))
    
    ticks_count: int = Field(default=0, nullable=False)
    is_closed: bool = Field(default=False)

    __table_args__ = (
        UniqueConstraint("timestamp", "exchange", "symbol", "timeframe", name="uix_exchange_symbol_tf_time"),
    )

# Mandatory Check Note:
# Alembic MUST be used to generate migrations for these tables before insertion:
# $ alembic revision --autogenerate -m "Add tables"
# $ alembic upgrade head
