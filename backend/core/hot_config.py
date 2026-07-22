import os
import json
import yaml
import asyncio
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field, ValidationError
from pydantic_settings import BaseSettings, SettingsConfigDict
import redis.asyncio as redis
import logging

# Configure basic logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("HotConfig")

class ExchangeConfig(BaseModel):
    enabled: bool = True
    base_url_ws: Optional[str] = None
    base_url_stream: Optional[str] = None
    host: Optional[str] = None
    port: Optional[int] = None
    reconnect_interval_sec: int = Field(default=5, ge=1, le=60)
    max_retries: int = Field(default=5, ge=1)
    active_pairs: List[str] = Field(default_factory=list)

class ProcessorConfig(BaseModel):
    batch_size: int = Field(default=500, ge=1, le=5000)
    batch_timeout_ms: int = Field(default=100, ge=10, le=1000)
    max_memory_mb: int = Field(default=200, ge=50, le=2048)
    active_timeframes: List[str] = Field(default_factory=lambda: ["1m", "15m", "30m", "1D"])

class CircuitBreakerConfig(BaseModel):
    failure_threshold: int = Field(default=5, ge=1)
    recovery_timeout_sec: int = Field(default=15, ge=1)
    half_open_retries: int = Field(default=2, ge=1)

class SystemConfigSchema(BaseModel):
    exchanges: Dict[str, ExchangeConfig] = Field(default_factory=dict)
    processor: ProcessorConfig = Field(default_factory=ProcessorConfig)
    circuit_breaker: CircuitBreakerConfig = Field(default_factory=CircuitBreakerConfig)

class EnvSettings(BaseSettings):
    """
    Secrets and environment variables that are loaded once via .env.
    """
    oanda_api_token: str = ""
    oanda_account_id: str = ""
    mt5_login: str = ""
    mt5_password: str = ""
    mt5_server: str = ""
    redis_url: str = "redis://localhost:6379"
    kafka_brokers: str = "localhost:9092"
    timescaledb_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/hft_db"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

class HotConfigManager:
    """
    1000% Modular Hot-Config Manager.
    Loads fallback from YAML, handles Redis Pub/Sub for live updates,
    and maintains strictly validated state in memory.
    """
    def __init__(self, config_path: str = "config.yml"):
        self.config_path = config_path
        self.env = EnvSettings()
        self.active_config: SystemConfigSchema = self._load_fallback_config()
        self.redis_client = None
        self.pubsub = None
        self._task = None

    def _load_fallback_config(self) -> SystemConfigSchema:
        if not os.path.exists(self.config_path):
            logger.warning(f"Fallback config file {self.config_path} not found. Using defaults.")
            return SystemConfigSchema()
        
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                data = yaml.safe_load(f) or {}
                # Strictly type validate using Pydantic
                config = SystemConfigSchema(**data)
                logger.info("Successfully loaded and validated fallback config.yml")
                return config
        except ValidationError as e:
            logger.error(f"Config Validation Error in {self.config_path}:\n{e.json()}")
            raise RuntimeError("CRITICAL: Invalid config structure in fallback config.")
        except Exception as e:
            logger.error(f"Failed to load fallback config: {e}")
            raise

    async def start_hot_reloader(self):
        """Starts the Redis Pub/Sub listener for real-time config updates."""
        try:
            self.redis_client = redis.from_url(self.env.redis_url)
            self.pubsub = self.redis_client.pubsub()
            await self.pubsub.subscribe("system_config_updates")
            logger.info("Subscribed to Redis channel 'system_config_updates' for Hot-Config.")
            self._task = asyncio.create_task(self._listen_for_updates())
        except Exception as e:
            logger.error(f"Could not connect to Redis for Hot-Config: {e}. Relying solely on local config.")

    async def _listen_for_updates(self):
        if not self.pubsub:
            return
        try:
            async for message in self.pubsub.listen():
                if message["type"] == "message":
                    try:
                        raw_data = message["data"].decode("utf-8")
                        new_config_dict = json.loads(raw_data)
                        
                        # Validate exactly
                        validated_config = SystemConfigSchema(**new_config_dict)
                        self.active_config = validated_config
                        
                        # Optional: persist to config.yml
                        self._persist_config(new_config_dict)
                        
                        logger.info("Hot-Config Update Received and Successfully Validated.")
                    except ValidationError as ve:
                        logger.error(f"Hot-Config Validation Failed. Ignoring update. Details: {ve}")
                    except json.JSONDecodeError:
                        logger.error("Hot-Config payload was not valid JSON.")
        except asyncio.CancelledError:
            logger.info("Hot-Config listener cancelled.")
        except Exception as e:
            logger.error(f"Hot-Config listener crashed: {e}")

    def _persist_config(self, config_dict: dict):
        try:
            with open(self.config_path, 'w', encoding='utf-8') as f:
                yaml.dump(config_dict, f, default_flow_style=False)
            logger.info("Persisted new Hot-Config to config.yml")
        except Exception as e:
            logger.error(f"Could not persist config to disk: {e}")

    async def stop(self):
        if self._task:
            self._task.cancel()
        if self.pubsub:
            await self.pubsub.close()
        if self.redis_client:
            await self.redis_client.close()

# Singleton instance to be imported across the system
config_manager = HotConfigManager(config_path=os.path.join(os.path.dirname(__file__), "..", "config.yml"))
