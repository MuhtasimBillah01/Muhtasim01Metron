import numpy as np
from numba import jit
from ...core.base_indicator import BaseIndicator
from ...core.indicator_factory import IndicatorFactory

@jit(nopython=True, cache=True)
def vectorized_vwap(high: np.ndarray, low: np.ndarray, close: np.ndarray, volume: np.ndarray) -> np.ndarray:
    """
    Volume Weighted Average Price.
    """
    typical_price = (high + low + close) / 3.0
    
    # O(1) step calculation via cumulative sum
    cum_pv = np.cumsum(typical_price * volume)
    cum_vol = np.cumsum(volume)
    
    out = np.full_like(close, np.nan)
    valid = cum_vol > 0
    out[valid] = cum_pv[valid] / cum_vol[valid]
    
    return out

@IndicatorFactory.register('VWAP')
class VWAPIndicator(BaseIndicator):
    """
    Volume Weighted Average Price (VWAP).
    Requires a 2D array [Open, High, Low, Close, Volume] (standard OHLCV).
    """
    def calculate(self, data: np.ndarray) -> np.ndarray:
        # Assuming data shape (N, 5) -> O, H, L, C, V
        if data.ndim != 2 or data.shape[1] < 5:
            raise ValueError("VWAP requires 2D array with at least 5 columns (O, H, L, C, V)")
            
        high = data[:, 1].astype(np.float64)
        low = data[:, 2].astype(np.float64)
        close = data[:, 3].astype(np.float64)
        volume = data[:, 4].astype(np.float64)
        
        return vectorized_vwap(high, low, close, volume)
