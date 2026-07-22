import json
import redis
import logging
from typing import Optional

logger = logging.getLogger(__name__)

class SMCPublisher:
    """
    Publishes the fully analyzed SMC and TA signals back to the Layer 8 High-Speed Memory Bus.
    Consumers (AI bots, Order Execution Engine, Frontend) can instantly subscribe to these signals.
    Includes a built-in fallback mechanism if Redis/Memurai goes down.
    """
    def __init__(self, redis_host="localhost", redis_port=6379):
        self.channel = "market:signals:SMC"
        self.internal_bus = [] # Fallback Memory Bus
        self.is_redis_active = False
        self.redis_client: Optional[redis.Redis] = None
        
        try:
            self.redis_client = redis.Redis(host=redis_host, port=redis_port, decode_responses=True)
            self.redis_client.ping()
            self.is_redis_active = True
            logger.info("[SMC Engine] Successfully connected to Redis/Memurai.")
        except Exception:
            logger.warning("[SMC Engine] Redis/Memurai not found! Falling back to Internal Memory Bus.")
            self.redis_client = None

    def publish_signal(self, symbol: str, timeframe: str, data: dict):
        """
        Data payload includes CHoCH, BoS, FVG, OB, and Supertrend states.
        """
        payload = {
            "symbol": symbol,
            "timeframe": timeframe,
            "signals": data
        }
        
        if self.is_redis_active and self.redis_client is not None:
            try:
                self.redis_client.publish(self.channel, json.dumps(payload))
                logger.debug(f"[SMC Engine] Redis Publish: {symbol} on {timeframe}")
                return
            except Exception as e:
                logger.error(f"[SMC Engine] Redis connection lost! Switching to Fallback: {e}")
                self.is_redis_active = False
                
        # FALLBACK MECHANISM (If Redis/Memurai is not installed or crashes)
        self.internal_bus.append(payload)
        # Prevent memory leaks by keeping only the last 1000 signals
        if len(self.internal_bus) > 1000:
            self.internal_bus.pop(0)
        logger.debug(f"[SMC Engine] Fallback Publish: {symbol} on {timeframe}")

# Global Publisher Instance
publisher = SMCPublisher()
