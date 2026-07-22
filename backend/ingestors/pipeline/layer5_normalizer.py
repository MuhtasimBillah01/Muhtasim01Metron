import time

class Layer5Normalizer:
    """
    Layer 5: Normalization.
    Standardizes timestamps to UTC Nanoseconds and enforces global symbol mapping.
    """
    
    # Internal map to standardize symbols (e.g., Binance uses BTCUSDT, MT5 uses BTCUSDm, etc.)
    # We map everything to standard format: BASE/QUOTE (e.g., BTC/USDT)
    SYMBOL_MAP = {
        "BTCUSDT": "BTC/USDT",
        "ETHUSDT": "ETH/USDT",
        "EURUSD": "EUR/USD",
        "XAUUSD": "XAU/USD",
        "BTCUSDm": "BTC/USD"
    }

    @staticmethod
    def normalize(event: dict) -> dict:
        normalized = event.copy()
        
        # 1. Symbol Normalization
        orig_sym = event["original_symbol"]
        normalized["symbol"] = Layer5Normalizer.SYMBOL_MAP.get(orig_sym, orig_sym) # Fallback to original if not mapped
        
        # 2. Timestamp Normalization (to nanoseconds)
        raw_ts = event.get("raw_timestamp", 0)
        
        if raw_ts == 0:
            # If broker didn't provide TS (like MT5 depth), generate precise local TS
            normalized["timestamp_ns"] = time.time_ns()
        else:
            # Assume raw_timestamp is in milliseconds (standard for Binance/MT5 ticks)
            # Convert ms to ns
            normalized["timestamp_ns"] = int(raw_ts * 1_000_000)
            
        return normalized
