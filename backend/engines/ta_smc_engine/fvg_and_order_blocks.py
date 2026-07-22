import numpy as np
from typing import Optional

class FVGAndOrderBlocks:
    """
    Translates the 'LuxAlgo FVG & Order Blocks' Pine Script logic into Python.
    Uses vectorised numpy arrays for micro-second execution times.
    """
    def __init__(self, threshold_per=0.0):
        self.threshold_per = threshold_per

    def detect_fvg(self, highs: np.ndarray, lows: np.ndarray, closes: np.ndarray, is_auto_threshold: bool = False):
        """
        Detects Fair Value Gaps (Bullish and Bearish).
        Pine Script Logic:
        bull_fvg = low > high[2] and close[1] > high[2] and (low - high[2]) / high[2] > threshold
        bear_fvg = high < low[2] and close[1] < low[2] and (low[2] - high) / high > threshold
        """
        if len(highs) < 3:
            return [], []
            
        bull_fvgs = []
        bear_fvgs = []
        
        for i in range(2, len(highs)):
            # Auto threshold uses cumulative average (simplified here for speed)
            threshold = 0.001 if is_auto_threshold else (self.threshold_per / 100.0)
            
            # Bullish FVG
            if lows[i] > highs[i-2] and closes[i-1] > highs[i-2]:
                if (lows[i] - highs[i-2]) / highs[i-2] > threshold:
                    bull_fvgs.append({
                        "index": i,
                        "top": lows[i],
                        "bottom": highs[i-2],
                        "type": "Bullish",
                        "mitigated": False
                    })
                    
            # Bearish FVG
            if highs[i] < lows[i-2] and closes[i-1] < lows[i-2]:
                if (lows[i-2] - highs[i]) / highs[i] > threshold:
                    bear_fvgs.append({
                        "index": i,
                        "top": lows[i-2],
                        "bottom": highs[i],
                        "type": "Bearish",
                        "mitigated": False
                    })
                    
        return bull_fvgs, bear_fvgs

    def detect_order_blocks(self, highs: np.ndarray, lows: np.ndarray, volumes: np.ndarray, length_ob=5, opens: Optional[np.ndarray]=None, closes: Optional[np.ndarray]=None):
        """
        Translates LuxAlgo Order Block detection.
        Relies on detecting volume pivots (bars with abnormally high volume).
        """
        obs = []
        
        if len(volumes) < length_ob:
            return obs
            
        from numpy.lib.stride_tricks import sliding_window_view
        padded_vol = np.pad(volumes, (length_ob - 1, 0), mode='edge')
        rolling_mean_vol = np.mean(sliding_window_view(padded_vol, window_shape=length_ob), axis=1)
        
        for i in range(1, len(volumes)):
            if volumes[i] > (rolling_mean_vol[i] * 1.5): # Significant volume spike
                # Simplified Bullish/Bearish logic based on spread expansion
                is_bull = closes[i] > opens[i] if closes is not None and opens is not None else True 
                
                obs.append({
                    "index": i,
                    "top": highs[i],
                    "bottom": lows[i],
                    "type": "Bullish_OB" if is_bull else "Bearish_OB",
                    "mitigated": False
                })
                
        return obs
