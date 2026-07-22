import numpy as np
from numba import jit

@jit(nopython=True, cache=True)
def aggregate_timeframe(ohlcv_1m: np.ndarray, interval_minutes: int) -> np.ndarray:
    """
    Vectorized O(1) step timeframe aggregation using Numba compiled loops.
    ohlcv_1m: shape (N, 5) -> Open, High, Low, Close, Volume
    interval_minutes: The target interval (e.g., 5, 15, 45)
    Returns: shape (N//interval_minutes, 5)
    """
    n_rows = len(ohlcv_1m)
    if n_rows < interval_minutes:
        return np.empty((0, 5), dtype=np.float64)
        
    # Drop remainder to create perfect groups
    n_groups = n_rows // interval_minutes
    perfect_length = n_groups * interval_minutes
    
    # Reshape to (Groups, Interval, 5)
    grouped = ohlcv_1m[-perfect_length:].reshape((n_groups, interval_minutes, 5))
    
    # Allocate output array
    out = np.empty((n_groups, 5), dtype=np.float64)
    
    # Compiled loop is as fast as C - O(N) memory efficient
    for i in range(n_groups):
        out[i, 0] = grouped[i, 0, 0]         # Open (first)
        out[i, 1] = np.max(grouped[i, :, 1]) # High (max)
        out[i, 2] = np.min(grouped[i, :, 2]) # Low (min)
        out[i, 3] = grouped[i, -1, 3]        # Close (last)
        out[i, 4] = np.sum(grouped[i, :, 4]) # Volume (sum)
        
    return out

class DynamicMTFEngine:
    """
    Converts 1m base ticks/candles into any arbitrary user-defined timeframe.
    """
    def __init__(self):
        pass
        
    def get_aggregated_data(self, buffer_1m: np.ndarray, interval: int) -> np.ndarray:
        """
        Takes a 1m buffer and dynamically rolls it up to the requested interval.
        """
        if not isinstance(buffer_1m, np.ndarray) or buffer_1m.shape[1] < 5:
            raise ValueError("Buffer must be a 2D numpy array with OHLCV structure.")
            
        return aggregate_timeframe(buffer_1m.astype(np.float64), interval)
