from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Numeric
from sqlalchemy.orm import declarative_base

Base = declarative_base()

class OHLCVAdvanced(Base):
    """
    1000% Professional TimescaleDB Schema for OHLCV data.
    """
    __tablename__ = 'ohlcv_advanced'
    
    # TimescaleDB requires timestamp to be part of the primary key for hypertables
    timestamp = Column(DateTime(timezone=True), primary_key=True)
    symbol = Column(String(20), primary_key=True)
    timeframe = Column(String(10), primary_key=True)
    
    open = Column(Numeric(18, 8))
    high = Column(Numeric(18, 8))
    low = Column(Numeric(18, 8))
    close = Column(Numeric(18, 8))
    volume = Column(Numeric(24, 8))
    taker_buy_volume = Column(Numeric(24, 8))
    funding_rate = Column(Numeric(10, 8), nullable=True)
    open_interest = Column(Numeric(24, 8), nullable=True)

class MarketMetrics(Base):
    """
    1000% Professional TimescaleDB Schema for Funding Rates and Open Interest.
    Decoupled from OHLCV for proper RAM and storage management.
    """
    __tablename__ = 'market_metrics'
    
    timestamp = Column(DateTime(timezone=True), primary_key=True)
    symbol = Column(String(20), primary_key=True)
    
    funding_rate = Column(Numeric(10, 8), nullable=True)
    open_interest = Column(Numeric(24, 8), nullable=True)

# Note: The hypertable creation statement (SELECT create_hypertable(...))
# will be executed automatically by the TimescaleDBManager upon startup.
