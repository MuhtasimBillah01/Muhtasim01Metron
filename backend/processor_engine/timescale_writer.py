import logging
from typing import List, Dict, Any
from sqlalchemy.dialects.postgresql import insert
from schemas.models import OHLCVAdvanced, MarketMetrics
from infra.databases.timescale_client import TimescaleDBManager

logger = logging.getLogger(__name__)

class TimescaleWriter:
    """
    Writes OHLCV and aggregated metrics to TimescaleDB.
    Uses asyncpg Bulk Inserts (UPSERT pattern) for safe handling of duplicate chunks.
    """
    def __init__(self, db_manager: TimescaleDBManager):
        self.db = db_manager

    async def initialize_schemas(self):
        """Phase 6/8 Audit: Ensure schemas are explicitly hypertables."""
        await self.db.create_hypertable('ohlcv_advanced', 'timestamp')
        await self.db.create_hypertable('market_metrics', 'timestamp')

    async def write_ohlcv(self, ohlcv_data: List[Dict[str, Any]]):
        if not ohlcv_data:
            return

        async with await self.db.get_session() as session:
            try:
                # PostgreSQL UPSERT (ON CONFLICT DO UPDATE)
                stmt = insert(OHLCVAdvanced).values(ohlcv_data)
                
                # If same timestamp + symbol + timeframe arrives, update it (useful for real-time incomplete candles)
                update_dict = {
                    c.name: c for c in stmt.excluded if not c.primary_key
                }
                
                stmt = stmt.on_conflict_do_update(
                    index_elements=['timestamp', 'symbol', 'timeframe'],
                    set_=update_dict
                )
                
                await session.execute(stmt)
                await session.commit()
                logger.debug(f"Inserted/Updated {len(ohlcv_data)} OHLCV candles in TimescaleDB.")
            except Exception as e:
                await session.rollback()
                logger.error(f"TimescaleDB Insert Error: {e}")

    async def write_metrics(self, metrics_data: List[Dict[str, Any]]):
        if not metrics_data:
            return

        async with await self.db.get_session() as session:
            try:
                stmt = insert(MarketMetrics).values(metrics_data)
                
                update_dict = {
                    c.name: getattr(stmt.excluded, c.name) 
                    for c in MarketMetrics.__table__.columns if not c.primary_key
                }
                
                stmt = stmt.on_conflict_do_update(
                    index_elements=['timestamp', 'symbol'],
                    set_=update_dict
                )
                
                await session.execute(stmt)
                await session.commit()
                logger.debug(f"Inserted/Updated {len(metrics_data)} Market Metrics in TimescaleDB.")
            except Exception as e:
                await session.rollback()
                logger.error(f"TimescaleDB Metrics Insert Error: {e}")
