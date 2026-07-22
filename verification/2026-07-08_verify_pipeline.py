import asyncio
import logging
from infra.hybrid_broker.redis_client import RedisManager
from infra.hybrid_broker.kafka_client import KafkaProducerManager
from infra.databases.clickhouse_client import ClickHouseManager
from infra.databases.timescale_client import TimescaleDBManager

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def verify_system():
    logger.info("=== HFT Pipeline System Verification ===")
    
    # 1. Verify Redis
    try:
        logger.info("Testing Redis Connection...")
        redis_mgr = RedisManager(host="localhost", port=6379, db=0)
        await redis_mgr.client.ping()
        logger.info("[OK] Redis Connected successfully.")
    except Exception as e:
        logger.error(f"[FAILED] Redis Error: {e}")

    # 2. Verify Kafka
    try:
        logger.info("Testing Kafka Connection...")
        # A simple producer init tests the basic C-bindings
        kafka_mgr = KafkaProducerManager(bootstrap_servers='localhost:9092')
        logger.info("[OK] Kafka Producer initialized successfully.")
    except Exception as e:
        logger.error(f"[FAILED] Kafka Error: {e}")

    # 3. Verify ClickHouse
    try:
        logger.info("Testing ClickHouse Connection...")
        # Since clickhouse-connect uses sync HTTP, we just init it
        # Note: If Clickhouse is not running, this will throw an error
        ch_mgr = ClickHouseManager(host='localhost', port=8123, username='default', password='password')
        logger.info("[OK] ClickHouse Connected successfully.")
    except Exception as e:
        logger.error(f"[FAILED] ClickHouse Error: {e}")

    # 4. Verify TimescaleDB
    try:
        logger.info("Testing TimescaleDB Connection...")
        ts_mgr = TimescaleDBManager(db_url="postgresql+asyncpg://user:password@localhost:5432/default_db")
        # Just grab a session to test engine connectivity
        async with ts_mgr.engine.connect() as conn:
            logger.info("[OK] TimescaleDB Connected successfully.")
    except Exception as e:
        logger.error(f"[FAILED] TimescaleDB Error: {e}")

    logger.info("=== Verification Complete ===")

if __name__ == "__main__":
    asyncio.run(verify_system())
