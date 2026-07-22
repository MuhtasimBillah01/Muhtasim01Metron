import asyncio
import logging
from enum import Enum
from typing import Callable, Any

logger = logging.getLogger("CircuitBreaker")

class CircuitState(Enum):
    CLOSED = "CLOSED"       # Normal operation
    OPEN = "OPEN"           # Failing, block calls
    HALF_OPEN = "HALF_OPEN" # Testing if recovered

class CircuitBreaker:
    """
    State-machine based Circuit Breaker with Exponential Backoff.
    Ensures that if an Exchange API goes down, we don't spam it and get banned.
    """
    def __init__(
        self,
        failure_threshold: int = 5,
        recovery_timeout_sec: int = 15,
        half_open_retries: int = 2
    ):
        self.failure_threshold = failure_threshold
        self.recovery_timeout_sec = recovery_timeout_sec
        self.half_open_retries = half_open_retries
        
        self.state = CircuitState.CLOSED
        self.failure_count = 0
        self.half_open_success_count = 0
        self.last_failure_time = 0.0

    async def call(self, func: Callable, *args, **kwargs) -> Any:
        """
        Wraps an async function call with Circuit Breaker logic.
        """
        if self.state == CircuitState.OPEN:
            current_time = asyncio.get_event_loop().time()
            # Calculate exponential backoff
            backoff_time = self.recovery_timeout_sec * (2 ** (self.failure_count - self.failure_threshold))
            # Cap backoff at 5 minutes
            backoff_time = min(backoff_time, 300)
            
            if current_time - self.last_failure_time > backoff_time:
                logger.info("Circuit Breaker entering HALF_OPEN state to test connection.")
                self.state = CircuitState.HALF_OPEN
            else:
                raise ConnectionError(f"Circuit Breaker is OPEN. Next retry in {backoff_time - (current_time - self.last_failure_time):.1f}s")

        try:
            result = await func(*args, **kwargs)
            self._on_success()
            return result
        except Exception as e:
            self._on_failure()
            raise e

    def _on_success(self):
        if self.state == CircuitState.HALF_OPEN:
            self.half_open_success_count += 1
            if self.half_open_success_count >= self.half_open_retries:
                logger.info("Circuit Breaker recovered. State: CLOSED.")
                self._reset()
        elif self.state == CircuitState.CLOSED:
            self._reset()

    def _on_failure(self):
        self.failure_count += 1
        self.last_failure_time = asyncio.get_event_loop().time()
        
        if self.state == CircuitState.HALF_OPEN:
            logger.warning("Circuit Breaker failed during HALF_OPEN. Reverting to OPEN.")
            self.state = CircuitState.OPEN
            self.half_open_success_count = 0
        elif self.failure_count >= self.failure_threshold:
            if self.state == CircuitState.CLOSED:
                logger.error(f"Circuit Breaker tripped! State: OPEN after {self.failure_count} failures.")
                self.state = CircuitState.OPEN

    def _reset(self):
        self.state = CircuitState.CLOSED
        self.failure_count = 0
        self.half_open_success_count = 0
