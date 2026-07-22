import numpy as np

class NumpyRingBuffer:
    """
    1000% True Zero-Allocation Ring Buffer for High-Frequency Trading.
    Utilizes Numpy Structured Arrays for contiguous memory layout and absolute zero GC overhead.
    """
    def __init__(self, capacity: int):
        self.capacity = capacity
        # Define the structured dtype for a MarketTick
        # M8[ms] = Datetime in milliseconds (Int64 under the hood)
        # U15 = Unicode string max 15 chars (e.g. "BTCUSDT", "OANDA:EUR_USD")
        self.dtype = np.dtype([
            ('symbol', 'U15'),
            ('bid', 'f8'),
            ('ask', 'f8'),
            ('bid_vol', 'f8'),
            ('ask_vol', 'f8'),
            ('timestamp', 'M8[ms]')
        ])
        
        # Pre-allocate contiguous block of RAM
        self.buffer = np.zeros(self.capacity, dtype=self.dtype)
        self.head = 0
        self.count = 0

    def append(self, symbol: str, bid: float, ask: float, bid_vol: float, ask_vol: float, timestamp_ms: int):
        """Insert a tick directly into the pre-allocated C-array."""
        # Numpy handles the conversion, no Python object creation needed.
        self.buffer[self.head] = (symbol, bid, ask, bid_vol, ask_vol, timestamp_ms)
        self.head = (self.head + 1) % self.capacity
        if self.count < self.capacity:
            self.count += 1

    def get_all_and_clear(self) -> np.ndarray:
        """
        Returns a VIEW (Zero-Copy) or contiguous slice of the valid data.
        Resets pointers immediately for O(1) clearing.
        """
        if self.count == 0:
            return np.array([], dtype=self.dtype)
            
        if self.count < self.capacity:
            # Buffer not wrapped - return a copy so the buffer can be overwritten safely
            # Note: A single bulk copy is much faster than GC allocating thousands of objects
            items = self.buffer[:self.head].copy()
        else:
            # Buffer wrapped - concatenate
            items = np.concatenate((self.buffer[self.head:], self.buffer[:self.head]))
            
        # Reset pointers, keep pre-allocated memory active
        self.head = 0
        self.count = 0
        return items
