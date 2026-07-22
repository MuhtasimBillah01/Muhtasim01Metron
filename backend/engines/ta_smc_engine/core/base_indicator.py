from abc import ABC, abstractmethod
import numpy as np

class BaseIndicator(ABC):
    """
    Abstract Base Class for all TA Indicators.
    Must enforce Zero-Copy Memory operations using numpy.
    """
    
    def __init__(self, **params):
        """
        Initialize indicator with its specific parameters (e.g., period=14).
        """
        self.params = params

    @abstractmethod
    def calculate(self, data: np.ndarray) -> np.ndarray:
        """
        Calculate the indicator values.
        
        Args:
            data (np.ndarray): The input price/volume data (e.g., Close prices).
            
        Returns:
            np.ndarray: The calculated indicator values, matching the input array shape.
        """
        pass
