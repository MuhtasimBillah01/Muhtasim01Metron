import numpy as np
from numba import jit

# 1000% Optimized Math Utilities for Indicators
# Using @jit to compile Python math to C-level machine code

@jit(nopython=True, cache=True)
def vectorized_sma(data: np.ndarray, period: int) -> np.ndarray:
    """
    Vectorized Simple Moving Average using Numba JIT.
    """
    out = np.full_like(data, np.nan)
    if len(data) < period:
        return out
        
    # First SMA value
    sum_val = np.sum(data[:period])
    out[period - 1] = sum_val / period
    
    # Rolling sum for O(N) performance instead of O(N*M)
    for i in range(period, len(data)):
        sum_val = sum_val + data[i] - data[i - period]
        out[i] = sum_val / period
        
    return out

@jit(nopython=True, cache=True)
def vectorized_ema(data: np.ndarray, period: int) -> np.ndarray:
    """
    Vectorized Exponential Moving Average using Numba JIT.
    """
    out = np.full_like(data, np.nan)
    if len(data) < period:
        return out
        
    multiplier = 2.0 / (period + 1.0)
    
    # Calculate SMA for the first EMA value
    sma = np.sum(data[:period]) / period
    out[period - 1] = sma
    
    # Calculate EMA for the rest
    for i in range(period, len(data)):
        if np.isnan(data[i]):
            out[i] = out[i-1] # Carry forward on missing data
        else:
            out[i] = (data[i] - out[i - 1]) * multiplier + out[i - 1]
            
    return out
