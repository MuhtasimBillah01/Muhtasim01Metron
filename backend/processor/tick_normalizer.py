import time
import logging
from typing import Any
from ingestors.core.models import MarketTick

logger = logging.getLogger(__name__)

class TickNormalizer:
    """
    Layer 3: Raw Data Ingestion & Normalization Layer.
    Converts raw payloads into standard MarketTick zero-copy datastructure.
    """
    
    @staticmethod
    def normalize_tv_quote(payload: dict[str, Any]) -> MarketTick | None:
        """
        Extracts price data from TradingView 'qsd' message.
        Expected format: {"m": "qsd", "p": ["session_id", {"n": "OANDA:EURUSD", "v": {"lp": 1.0, "bid": 1.0, "ask": 1.0...}}]}
        """
        try:
            message_type = payload.get("m")
            if message_type != "qsd":
                return None
                
            data = payload.get("p", [])
            if len(data) < 2:
                return None
                
            quote_data = data[1]
            symbol = quote_data.get("n", "UNKNOWN")
            if ":" in symbol:
                symbol = symbol.split(":")[1]
            
            # Normalize EURUSD to EUR_USD for Oanda DB compatibility
            if len(symbol) == 6 and symbol.isalpha():
                symbol = f"{symbol[:3]}_{symbol[3:]}"
            values = quote_data.get("v", {})
            
            # TV might send partial updates. We only create a tick if we have bid/ask or lp.
            # Usually, real-time FX ticks have bid/ask.
            bid = values.get("bid")
            ask = values.get("ask")
            last_price = values.get("lp")
            volume = values.get("volume", 0.0)
            
            # If no bid/ask, use last price for both (fallback for some symbols)
            if bid is None or ask is None:
                if last_price is not None:
                    bid = last_price
                    ask = last_price
                else:
                    return None
                    
            return MarketTick(
                symbol=symbol,
                exchange="tradingview",
                timestamp=time.time(), # Ingress timestamp
                bid=float(bid),
                ask=float(ask),
                volume=float(volume)
            )
        except Exception as e:
            logger.error(f"Error normalizing TV quote: {e}")
            return None
