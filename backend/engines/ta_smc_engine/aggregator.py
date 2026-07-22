import numpy as np
import logging

logger = logging.getLogger(__name__)

class NumpyRingBuffer:
    """
    Ultra-fast 2D NumPy Ring Buffer for OHLCV data.
    Uses pre-allocated contiguous memory to ensure O(1) memory footprint and ZERO Garbage Collection overhead.
    """
    # __slots__ disables __dict__ to strictly manage RAM per instance
    __slots__ = ['capacity', 'data', 'head', 'count', 'current_timestamp']
    
    def __init__(self, capacity: int, columns: int = 7):
        self.capacity = capacity
        # Float64 ensures precision parity with DB and Exchange
        # Columns: 0:T, 1:O, 2:H, 3:L, 4:C, 5:V, 6:Ticks
        self.data = np.zeros((capacity, columns), dtype=np.float64)
        self.head = -1
        self.count = 0
        self.current_timestamp = 0.0
        
    def append_new(self, timestamp: float, price: float, volume: float):
        self.head = (self.head + 1) % self.capacity
        self.current_timestamp = timestamp
        
        # Update row directly using index, bypassing Python object creation
        self.data[self.head, 0] = timestamp
        self.data[self.head, 1] = price  # O
        self.data[self.head, 2] = price  # H
        self.data[self.head, 3] = price  # L
        self.data[self.head, 4] = price  # C
        self.data[self.head, 5] = volume # V
        self.data[self.head, 6] = 1.0    # Ticks Count
        
        if self.count < self.capacity:
            self.count += 1
            
    def update_current(self, price: float, volume: float):
        # Update High
        if price > self.data[self.head, 2]:
            self.data[self.head, 2] = price
        # Update Low
        if price < self.data[self.head, 3]:
            self.data[self.head, 3] = price
        # Update Close
        self.data[self.head, 4] = price
        # Add Volume
        self.data[self.head, 5] += volume
        # Add Tick Count
        self.data[self.head, 6] += 1.0

    def get_arrays(self):
        if self.count == 0:
            empty = np.array([], dtype=np.float64)
            return empty, empty, empty, empty, empty, empty
            
        if self.count < self.capacity:
            ordered = self.data[:self.count]
        else:
            start_idx = (self.head + 1) % self.capacity
            ordered = np.concatenate((self.data[start_idx:], self.data[:start_idx]), axis=0)
            
        return (
            ordered[:, 0], # T
            ordered[:, 1], # O
            ordered[:, 2], # H
            ordered[:, 3], # L
            ordered[:, 4], # C
            ordered[:, 5], # V
            ordered[:, 6]  # Ticks
        )

class CandleAggregator:
    """
    Aggregates ultra-fast tick data from Layer 8 (Redis) into OHLCV candles.
    Uses Pre-allocated 2D NumPy Ring Buffers for ZERO Garbage Collection overhead.
    """
    def __init__(self, max_candles=500):
        self.max_candles = max_candles
        # Dynamically fetch active timeframes (mocking if not present in config)
        from backend.core.hot_config import config_manager
        # We define common mappings to seconds
        tf_mapping = {"1m": 60, "5m": 300, "15m": 900, "30m": 1800, "1h": 3600, "4h": 14400, "1D": 86400}
        # If HotConfig doesn't have active_timeframes yet, fallback to these defaults
        active_tfs = getattr(config_manager.active_config.processor, "active_timeframes", ["1m", "15m", "30m", "1D"])
        
        self.timeframes = {tf: tf_mapping[tf] for tf in active_tfs if tf in tf_mapping}
        
        # Structure: self.buffers[symbol][timeframe] = NumpyRingBuffer
        self.buffers = {}

    def _initialize_symbol(self, symbol: str):
        if symbol not in self.buffers:
            self.buffers[symbol] = {
                tf: NumpyRingBuffer(capacity=self.max_candles)
                for tf in self.timeframes.keys()
            }

    def process_tick(self, symbol: str, exchange: str, price: float, volume: float, timestamp_ms: int):
        self._initialize_symbol(symbol)
        
        timestamp_sec = timestamp_ms / 1000.0
        closed_candles = []
        
        for tf, duration in self.timeframes.items():
            candle_start = float(int(timestamp_sec // duration) * duration)
            
            buf = self.buffers[symbol][tf]
            
            if buf.count == 0:
                buf.append_new(candle_start, price, volume)
            elif buf.current_timestamp < candle_start:
                # PREVIOUS CANDLE IS CLOSED! Extract before overwriting.
                # Must cast np.float64 to native Python float/int for JSON serialization
                closed_candle = {
                    "symbol": symbol,
                    "exchange": exchange,
                    "timeframe": tf,
                    "timestamp": float(buf.data[buf.head, 0]),
                    "open": float(buf.data[buf.head, 1]),
                    "high": float(buf.data[buf.head, 2]),
                    "low": float(buf.data[buf.head, 3]),
                    "close": float(buf.data[buf.head, 4]),
                    "volume": float(buf.data[buf.head, 5]),
                    "ticks_count": int(buf.data[buf.head, 6]),
                    "is_closed": True
                }
                closed_candles.append(closed_candle)
                
                # New candle
                buf.append_new(candle_start, price, volume)
            elif buf.current_timestamp == candle_start:
                # Update existing candle
                buf.update_current(price, volume)
                
        return closed_candles

    def get_numpy_arrays(self, symbol: str, tf: str):
        if symbol not in self.buffers or tf not in self.buffers[symbol]:
            return None, None, None, None, None, None
            
        return self.buffers[symbol][tf].get_arrays()

# Global Aggregator Instance
aggregator = CandleAggregator(max_candles=500)
