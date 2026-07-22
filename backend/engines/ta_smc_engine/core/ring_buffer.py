import numpy as np

class NumpyRingBuffer:
    """
    O(1) Memory Manager for Time Series Data.
    Pre-allocates memory and overwrites the oldest data to avoid GC pauses.
    Crucial for HFT performance in Python.
    """
    __slots__ = ('capacity', 'data', 'index', 'is_full')

    def __init__(self, capacity: int, dtype=np.float64):
        self.capacity = capacity
        # Pre-allocate contiguous memory initialized to NaN
        self.data = np.full(capacity, np.nan, dtype=dtype)
        self.index = 0
        self.is_full = False

    def append(self, value: float):
        """
        O(1) insertion. Overwrites oldest data when capacity is reached.
        """
        self.data[self.index] = value
        self.index += 1
        if self.index >= self.capacity:
            self.index = 0
            self.is_full = True

    def get_array(self) -> np.ndarray:
        """
        Returns the data in chronological order.
        Time complexity: O(N) only when returning the full array, but 
        memory allocations are avoided.
        """
        if not self.is_full:
            return self.data[:self.index]
        return np.concatenate((self.data[self.index:], self.data[:self.index]))
