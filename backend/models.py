from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, JSON
from db_session import Base
import datetime

class BotConfig(Base):
    __tablename__ = "bot_configs"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    market_type = Column(String, index=True) # crypto, forex, commodity, stock
    exchange = Column(String)
    symbol = Column(String, index=True) # BTC/USDT, EURUSD, XAUUSD
    trading_mode = Column(String) # spot, futures, standard
    trading_environment = Column(String, default="paper") # paper, real
    status = Column(String, default="stopped", index=True) # running, stopped
    
    strategy_config = Column(JSON)
    risk_config = Column(JSON)
    indicator_config = Column(JSON)
    mtf_config = Column(JSON) # Stores Start Time, End Time, and Interval

    
    created_at = Column(DateTime, default=lambda: datetime.datetime.now(datetime.timezone.utc))

class ApiKey(Base):
    __tablename__ = "api_keys"

    id = Column(Integer, primary_key=True, index=True)
    platform = Column(String, unique=True, index=True) # binance, exness, mt5
    api_key = Column(String)
    api_secret = Column(String)
    account_id = Column(String, nullable=True) # Usually required for MT5/Exness login
    server = Column(String, nullable=True) # Usually required for MT5 server

class MarketSymbol(Base):
    __tablename__ = "market_symbols"

    id = Column(Integer, primary_key=True, index=True)
    exchange = Column(String, index=True)
    symbol = Column(String, index=True)
    name = Column(String, nullable=True)
    market_type = Column(String, index=True) # crypto, forex, stock, commodity
    mode = Column(String, index=True) # spot, futures, equities, cfd
    updated_at = Column(DateTime, default=lambda: datetime.datetime.now(datetime.timezone.utc), onupdate=lambda: datetime.datetime.now(datetime.timezone.utc))
