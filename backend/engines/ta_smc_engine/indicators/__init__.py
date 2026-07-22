# Auto-discovery & Factory Registration
# By importing these here, they automatically register themselves with IndicatorFactory

from .trend.sma import SMAIndicator
from .trend.ema import EMAIndicator, EMACrossIndicator
from .momentum.rsi import RSIIndicator
from .volume.vwap import VWAPIndicator

__all__ = [
    'SMAIndicator',
    'EMAIndicator',
    'EMACrossIndicator',
    'RSIIndicator',
    'VWAPIndicator'
]
