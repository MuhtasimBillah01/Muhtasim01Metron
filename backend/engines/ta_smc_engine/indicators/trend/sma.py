import numpy as np
from ...core.base_indicator import BaseIndicator
from ...core.indicator_factory import IndicatorFactory
from ...core.math_utils import vectorized_sma

@IndicatorFactory.register('SMA')
class SMAIndicator(BaseIndicator):
    """
    Simple Moving Average (SMA) Indicator.
    Expected params: period (int)
    """
    def __init__(self, **params):
        super().__init__(**params)
        self.period = params.get('period', 14)

    def calculate(self, data: np.ndarray) -> np.ndarray:
        # Enforce Float64 memory efficiency
        if not isinstance(data, np.ndarray) or data.dtype != np.float64:
            data = np.asarray(data, dtype=np.float64)
            
        # O(1) step vector calculation using Numba
        return vectorized_sma(data, self.period)
