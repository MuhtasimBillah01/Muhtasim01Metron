import numpy as np
from numba import jit
from ...core.base_indicator import BaseIndicator
from ...core.indicator_factory import IndicatorFactory

@jit(nopython=True, cache=True)
def vectorized_rsi(data: np.ndarray, period: int) -> np.ndarray:
    """
    Wilder's RSI Vectorized implementation.
    """
    out = np.full_like(data, np.nan)
    if len(data) <= period:
        return out
        
    deltas = np.diff(data)
    gains = np.maximum(deltas, 0.0)
    losses = np.maximum(-deltas, 0.0)
    
    # First average gain and loss (SMA)
    avg_gain = np.sum(gains[:period]) / period
    avg_loss = np.sum(losses[:period]) / period
    
    if avg_loss == 0:
        out[period] = 100.0
    else:
        rs = avg_gain / avg_loss
        out[period] = 100.0 - (100.0 / (1.0 + rs))
        
    # Wilder's Smoothing for O(N) performance
    for i in range(period + 1, len(data)):
        avg_gain = (avg_gain * (period - 1) + gains[i - 1]) / period
        avg_loss = (avg_loss * (period - 1) + losses[i - 1]) / period
        
        if avg_loss == 0:
            out[i] = 100.0
        else:
            rs = avg_gain / avg_loss
            out[i] = 100.0 - (100.0 / (1.0 + rs))
            
    return out

@IndicatorFactory.register('RSI')
class RSIIndicator(BaseIndicator):
    """
    Relative Strength Index (RSI).
    Expected params: period (int)
    """
    def __init__(self, **params):
        super().__init__(**params)
        self.period = params.get('period', 14)

    def calculate(self, data: np.ndarray) -> np.ndarray:
        if not isinstance(data, np.ndarray) or data.dtype != np.float64:
            data = np.asarray(data, dtype=np.float64)
            
        return vectorized_rsi(data, self.period)
