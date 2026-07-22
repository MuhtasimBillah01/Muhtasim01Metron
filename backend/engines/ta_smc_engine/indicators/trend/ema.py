import numpy as np
from ...core.base_indicator import BaseIndicator
from ...core.indicator_factory import IndicatorFactory
from ...core.math_utils import vectorized_ema

@IndicatorFactory.register('EMA')
class EMAIndicator(BaseIndicator):
    """
    Exponential Moving Average (EMA) Indicator.
    Expected params: period (int)
    """
    def __init__(self, **params):
        super().__init__(**params)
        self.period = params.get('period', 14)

    def calculate(self, data: np.ndarray) -> np.ndarray:
        if not isinstance(data, np.ndarray) or data.dtype != np.float64:
            data = np.asarray(data, dtype=np.float64)
            
        return vectorized_ema(data, self.period)

@IndicatorFactory.register('EMA_CROSS')
class EMACrossIndicator(BaseIndicator):
    """
    EMA Cross Indicator (e.g. 9 and 29 cross).
    Expected params: fast_period (int), slow_period (int)
    Returns an array where 1 = Bullish Cross, -1 = Bearish Cross, 0 = No Cross
    """
    def __init__(self, **params):
        super().__init__(**params)
        self.fast_period = params.get('fast_period', 9)
        self.slow_period = params.get('slow_period', 29)
        
        # Leverage factory instantiations
        self.fast_ema = EMAIndicator(period=self.fast_period)
        self.slow_ema = EMAIndicator(period=self.slow_period)

    def calculate(self, data: np.ndarray) -> np.ndarray:
        fast_line = self.fast_ema.calculate(data)
        slow_line = self.slow_ema.calculate(data)
        
        signals = np.zeros_like(data)
        
        if len(data) < 2:
            return signals
            
        # Fast, O(1) vectorized crossing logic
        # 1 means fast crosses over slow (Bullish)
        # -1 means fast crosses under slow (Bearish)
        prev_fast = fast_line[:-1]
        prev_slow = slow_line[:-1]
        curr_fast = fast_line[1:]
        curr_slow = slow_line[1:]
        
        bullish_cross = (prev_fast <= prev_slow) & (curr_fast > curr_slow)
        bearish_cross = (prev_fast >= prev_slow) & (curr_fast < curr_slow)
        
        signals[1:][bullish_cross] = 1.0
        signals[1:][bearish_cross] = -1.0
        
        return signals
