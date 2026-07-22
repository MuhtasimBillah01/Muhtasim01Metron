import numpy as np
from numba import jit

@jit(nopython=True, cache=True)
def calculate_atr_volatility(high: np.ndarray, low: np.ndarray, close: np.ndarray, period: int = 14) -> float:
    if len(close) < period + 1:
        return 0.0
        
    tr = np.zeros_like(close)
    for i in range(1, len(close)):
        hl = high[i] - low[i]
        hc = np.abs(high[i] - close[i-1])
        lc = np.abs(low[i] - close[i-1])
        tr[i] = max(hl, hc, lc)
        
    # Simple average for base volatility metric as a percentage of price
    return np.mean(tr[-period:]) / np.mean(close[-period:]) * 100.0

class AISuggester:
    """
    Suggests the optimal trading interval based on current market noise (ATR % relative to price).
    """
    @staticmethod
    def suggest_best_interval(ohlcv_1m: np.ndarray) -> dict:
        """
        Returns a dictionary with the recommended interval and a reasoning string.
        """
        if len(ohlcv_1m) < 60:
            return {"interval": 1, "reason": "Insufficient data to analyze noise, defaulting to 1m."}
            
        high = ohlcv_1m[:, 1]
        low = ohlcv_1m[:, 2]
        close = ohlcv_1m[:, 3]
        
        # Calculate Volatility % over the last 60 minutes
        vol_pct = calculate_atr_volatility(high, low, close, period=60)
        
        # Simple AI heuristic mapping Volatility to Timeframes
        if vol_pct > 0.5:
            interval = 15
            reason = f"High market noise (Volatility: {vol_pct:.2f}%). Trading on a 15m interval is highly recommended to avoid fakeouts."
        elif vol_pct > 0.2:
            interval = 5
            reason = f"Moderate volatility ({vol_pct:.2f}%). A 5m interval offers a balanced risk-to-reward ratio."
        else:
            interval = 1
            reason = f"Low volatility ({vol_pct:.2f}%). Scalping on the 1m interval is optimal."
            
        return {
            "interval": interval,
            "reason": reason,
            "volatility_score": round(vol_pct, 4)
        }
