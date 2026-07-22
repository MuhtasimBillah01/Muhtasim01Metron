import asyncio
import logging
import signal
from abc import ABC, abstractmethod
from typing import Any
from backend.core.circuit_breaker import CircuitBreaker
from backend.core.hot_config import config_manager
from backend.ingestion.models import MarketTick

logger = logging.getLogger("BaseStreamer")

class BaseStreamer(ABC):
    """
    Abstract Base Class for all stream connectors following SOLID principles.
    Implements standard Graceful Shutdown, Dead Letter Queue (DLQ) hooks, and Resiliency.
    """
    def __init__(self, exchange_name: str):
        self.exchange_name = exchange_name
        
        # Load specific config for this exchange
        self.config = config_manager.active_config.exchanges.get(exchange_name)
        if not self.config:
            raise ValueError(f"No configuration found for exchange: {exchange_name}")

        circuit_config = config_manager.active_config.circuit_breaker
        self.circuit_breaker = CircuitBreaker(
            failure_threshold=circuit_config.failure_threshold,
            recovery_timeout_sec=circuit_config.recovery_timeout_sec,
            half_open_retries=circuit_config.half_open_retries
        )
        
        self.is_running = False
        self._dlq = [] # Dead Letter Queue buffer

        # Register graceful shutdown signals
        self._register_signals()

    def _register_signals(self):
        try:
            loop = asyncio.get_running_loop()
            for sig in (signal.SIGINT, signal.SIGTERM):
                loop.add_signal_handler(sig, lambda: asyncio.create_task(self.graceful_shutdown()))
        except NotImplementedError:
            # Add signal handlers might not work on Windows without careful loop mgmt
            logger.warning("Signal handlers not fully supported on this OS loop, relying on explicit close().")

    @abstractmethod
    async def connect(self):
        """Establish connection to the exchange (WS, HTTP, etc.)"""
        pass

    @abstractmethod
    async def stream(self):
        """Continuously receive data from the exchange."""
        pass
    
    @abstractmethod
    async def close(self):
        """Close connection explicitly."""
        pass

    async def run(self):
        """
        Main loop for the streamer with built-in resiliency.
        """
        if not self.config.enabled:
            logger.info(f"Streamer for {self.exchange_name} is disabled in config.")
            return

        self.is_running = True
        logger.info(f"Starting streamer for {self.exchange_name}")
        
        while self.is_running:
            try:
                await self.circuit_breaker.call(self.connect)
                await self.stream()
            except asyncio.CancelledError:
                logger.info(f"Streamer {self.exchange_name} task cancelled.")
                break
            except Exception as e:
                logger.error(f"Streamer {self.exchange_name} encountered error: {e}")
                # Wait before attempting reconnect
                await asyncio.sleep(self.config.reconnect_interval_sec)

        await self.close()
        await self._flush_dlq()

    def push_to_dlq(self, raw_data: Any, error: str):
        """
        If a message cannot be parsed or routed, it goes here to prevent data loss.
        """
        logger.error(f"DLQ push for {self.exchange_name}: {error} | Data: {raw_data}")
        self._dlq.append({"data": raw_data, "error": error})
        # In a real system, you'd flush this to a file or a dedicated Kafka DLQ topic regularly.

    async def _flush_dlq(self):
        """Flush Dead Letter Queue to disk or persistence on shutdown."""
        if not self._dlq:
            return
        logger.warning(f"Flushing {len(self._dlq)} items from DLQ for {self.exchange_name} to disk.")
        import json
        import os
        from datetime import datetime, timezone
        
        os.makedirs("logs/dlq", exist_ok=True)
        filename = f"logs/dlq/{self.exchange_name}_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}.json"
        with open(filename, "w") as f:
            json.dump(self._dlq, f, default=str)
        
        self._dlq.clear()

    async def graceful_shutdown(self):
        """Invoked on SIGTERM/SIGINT."""
        logger.info(f"Initiating graceful shutdown for {self.exchange_name} streamer...")
        self.is_running = False
        await self.close()
        await self._flush_dlq()
