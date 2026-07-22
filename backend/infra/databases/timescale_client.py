import logging
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy import text

logger = logging.getLogger(__name__)

class TimescaleDBManager:
    """
    1000% Professional TimescaleDB Async Connection Manager.
    Uses asyncpg under the hood for ultra-fast non-blocking DB calls.
    Proper RAM and connection pool management.
    """
    def __init__(self, db_url: str):
        # Example URL: "postgresql+asyncpg://user:password@localhost:5432/default_db"
        self.engine = create_async_engine(
            db_url,
            pool_size=20,
            max_overflow=10,
            pool_pre_ping=True,
            echo=False
        )
        self.SessionLocal = async_sessionmaker(
            bind=self.engine,
            expire_on_commit=False,
            class_=AsyncSession
        )

    async def create_hypertable(self, table_name: str, time_column: str = "timestamp"):
        """Ensures the table is converted to a TimescaleDB hypertable for performance."""
        async with self.engine.begin() as conn:
            # Check if it's already a hypertable
            check_sql = text(f"SELECT * FROM timescaledb_information.hypertables WHERE hypertable_name = '{table_name}';")
            result = await conn.execute(check_sql)
            if not result.fetchone():
                logger.info(f"Converting {table_name} to TimescaleDB Hypertable...")
                await conn.execute(text(f"SELECT create_hypertable('{table_name}', '{time_column}');"))
            else:
                logger.debug(f"{table_name} is already a hypertable.")

    async def get_session(self) -> AsyncSession:
        return self.SessionLocal()

    async def close(self):
        """Graceful shutdown of database connections."""
        await self.engine.dispose()
        logger.info("TimescaleDB connection pool closed gracefully.")
