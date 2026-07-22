import redis.asyncio as redis
import logging
import json
from typing import Any, Dict

logger = logging.getLogger(__name__)

class RedisManager:
    """
    Ultra-low latency Redis Pub/Sub Client.
    Used for instant trading signals and rapid internal messaging.
    Proper RAM management via connection pooling.
    """
    def __init__(self, host: str = "localhost", port: int = 6379, db: int = 0):
        self.pool = redis.ConnectionPool.from_url(f"redis://{host}:{port}/{db}")
        self.client = redis.Redis.from_pool(self.pool)
    
    async def publish(self, channel: str, message: Dict[str, Any]):
        """Publish a real-time signal."""
        try:
            await self.client.publish(channel, json.dumps(message))
        except Exception as e:
            logger.error(f"Redis Publish Error on {channel}: {e}")

    async def close(self):
        """Graceful shutdown method to clear connections."""
        await self.client.aclose()
        await self.pool.disconnect()
        logger.info("Redis connections closed gracefully.")

# Dependency Injection factory pattern
async def get_redis_manager(host: str = "localhost", port: int = 6379) -> RedisManager:
    return RedisManager(host, port)
