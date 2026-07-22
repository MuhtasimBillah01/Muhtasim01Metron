import numpy as np

class ReversalPatterns:
    """
    Translates the 'Three-Bar Reversal Pattern Recognition' Pine Script logic into Python.
    Detects market reversals by looking at specific 3-candle momentum/exhaustion phases.
    """
    
    def detect_three_bar_reversal(self, opens: np.ndarray, highs: np.ndarray, lows: np.ndarray, closes: np.ndarray):
        """
        isBullishReversal3BR() =>
            (close[2] < open[2]) and
            (low[1] < low[2]) and (high[1] < high[2]) and (close[1] < open[1]) and
            (close > open) and (high > high[2])
            
        isBearishReversal3BR() =>
            (close[2] > open[2]) and
            (high[1] > high[2]) and (low[1] > low[2]) and (close[1] > open[1]) and
            (close < open) and (low < low[2])
        """
        bullish_reversals = []
        bearish_reversals = []
        
        if len(closes) < 3:
            return bullish_reversals, bearish_reversals
            
        for i in range(2, len(closes)):
            # Bullish
            cond_1 = closes[i-2] < opens[i-2]
            cond_2 = (lows[i-1] < lows[i-2]) and (highs[i-1] < highs[i-2]) and (closes[i-1] < opens[i-1])
            cond_3 = (closes[i] > opens[i]) and (highs[i] > highs[i-2])
            
            if cond_1 and cond_2 and cond_3:
                bullish_reversals.append({"index": i, "type": "Bullish_3BR", "trigger_price": closes[i]})
                
            # Bearish
            b_cond_1 = closes[i-2] > opens[i-2]
            b_cond_2 = (highs[i-1] > highs[i-2]) and (lows[i-1] > lows[i-2]) and (closes[i-1] > opens[i-1])
            b_cond_3 = (closes[i] < opens[i]) and (lows[i] < lows[i-2])
            
            if b_cond_1 and b_cond_2 and b_cond_3:
                bearish_reversals.append({"index": i, "type": "Bearish_3BR", "trigger_price": closes[i]})
                
        return bullish_reversals, bearish_reversals
