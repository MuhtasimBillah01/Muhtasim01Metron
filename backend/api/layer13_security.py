import logging
from fastapi import Security, HTTPException, status
from fastapi.security import APIKeyHeader
import time

logger = logging.getLogger(__name__)

class Layer13Security:
    """
    Layer 13: Authentication, Security & Rate Limiting.
    Validates API Keys before letting the frontend access Layer 12.
    Prevents DDoS and unauthorized access.
    """
    
    API_KEY_NAME = "X-API-KEY"
    api_key_header = APIKeyHeader(name=API_KEY_NAME, auto_error=False)
    
    # In production, this comes from DB or ENV
    VALID_API_KEYS = {"antigravity-secret-key-2026"}
    
    # Basic Rate Limiting state: { "ip/key": [timestamps] }
    rate_limits = {}
    MAX_REQUESTS_PER_SECOND = 10

    @classmethod
    async def verify_api_key(cls, api_key: str = Security(api_key_header)):
        """Dependency for FastAPI HTTP routes to check auth."""
        if not api_key:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Missing API Key",
            )
            
        if api_key not in cls.VALID_API_KEYS:
            logger.warning(f"Unauthorized access attempt with key: {api_key}")
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Invalid API Key",
            )
            
        # Basic Rate Limiting
        now = time.time()
        cls.rate_limits.setdefault(api_key, [])
        # Filter timestamps older than 1 second
        cls.rate_limits[api_key] = [t for t in cls.rate_limits[api_key] if now - t < 1.0]
        
        if len(cls.rate_limits[api_key]) >= cls.MAX_REQUESTS_PER_SECOND:
            logger.warning(f"Rate limit exceeded for key: {api_key}")
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Rate limit exceeded. Max 10 requests per second.",
            )
            
        cls.rate_limits[api_key].append(now)
        return api_key

# Function to inject into Layer 12 routes
verify_auth = Layer13Security.verify_api_key
