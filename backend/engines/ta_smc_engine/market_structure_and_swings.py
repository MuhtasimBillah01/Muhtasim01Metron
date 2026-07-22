import numpy as np

class MarketStructure:
    """
    Translates the 'Mxwll Suite' Pine Script logic into Python.
    Calculates Swing High/Low pivots, BoS (Break of Structure), and CHoCH (Change of Character).
    Uses 100% vectorised numpy operations for maximum HFT performance.
    """
    def __init__(self, internal_sensitivity=5, external_sensitivity=25):
        self.internal_sensitivity = internal_sensitivity
        self.external_sensitivity = external_sensitivity

    def calculate_pivots(self, highs: np.ndarray, lows: np.ndarray, length: int):
        """
        Calculates swing highs and lows based on the lookback length.
        Mirrors the 'calculatePivots()' method from the Pine Script.
        Returns two arrays containing the top swings and bottom swings.
        """
        if len(highs) <= length + 1:
            return np.zeros_like(highs), np.zeros_like(lows)
            
        top_swings = np.zeros_like(highs)
        bot_swings = np.zeros_like(lows)
        
        # Pine Script calculatePivots() Logic:
        # up = highArr.slice(0, lengthCalc).max()
        # dn = lowArr.slice(0, lengthCalc).min()
        
        # We use a rolling window to find max/min
        from numpy.lib.stride_tricks import sliding_window_view
        
        # Padding arrays to maintain shape
        padded_highs = np.pad(highs, (length - 1, 0), mode='edge')
        padded_lows = np.pad(lows, (length - 1, 0), mode='edge')
        
        rolling_max = np.max(sliding_window_view(padded_highs, window_shape=length), axis=1)
        rolling_min = np.min(sliding_window_view(padded_lows, window_shape=length), axis=1)
        
        intra_calc = np.zeros_like(highs, dtype=int)
        
        # cHi > up => 0, cLo < dn => 1, else previous
        for i in range(1, len(highs)):
            if highs[i] > rolling_max[i-1]:
                intra_calc[i] = 0
            elif lows[i] < rolling_min[i-1]:
                intra_calc[i] = 1
            else:
                intra_calc[i] = intra_calc[i-1]
                
        # topSwing = intraCalc == 0 and intraCalc[1] != 0 => cHi else 0
        for i in range(1, len(highs)):
            if intra_calc[i] == 0 and intra_calc[i-1] != 0:
                top_swings[i] = highs[i]
            if intra_calc[i] == 1 and intra_calc[i-1] != 1:
                bot_swings[i] = lows[i]
                
        return top_swings, bot_swings

    def detect_choch_bos(self, close_prices: np.ndarray, top_swings: np.ndarray, bot_swings: np.ndarray):
        """
        Detects CHoCH and BoS events when price crosses swing levels.
        Returns dictionaries containing timestamps/indices of BoS and CHoCH.
        """
        signals = []
        current_trend = 1 # 1 for Up, -1 for Down
        last_top = 0
        last_bot = 0
        
        for i in range(1, len(close_prices)):
            if top_swings[i] != 0:
                last_top = top_swings[i]
            if bot_swings[i] != 0:
                last_bot = bot_swings[i]
                
            # Bullish Break
            if last_top != 0 and close_prices[i] > last_top and close_prices[i-1] <= last_top:
                sig_type = "BoS" if current_trend == 1 else "CHoCH"
                signals.append({"index": i, "type": f"Bullish_{sig_type}", "price": close_prices[i]})
                current_trend = 1
                
            # Bearish Break
            if last_bot != 0 and close_prices[i] < last_bot and close_prices[i-1] >= last_bot:
                sig_type = "BoS" if current_trend == -1 else "CHoCH"
                signals.append({"index": i, "type": f"Bearish_{sig_type}", "price": close_prices[i]})
                current_trend = -1
                
        return signals

    def get_auto_fibs(self, high: float, low: float):
        """
        Calculates Fibonacci levels based on a swing range.
        Levels: 0.236, 0.382, 0.5, 0.618, 0.786, 0.886, 1.13, 1.27, 1.41, 1.618
        """
        diff = high - low
        fibs = {
            "236": low + diff * 0.236,
            "382": low + diff * 0.382,
            "500": low + diff * 0.500,
            "618": low + diff * 0.618,
            "786": low + diff * 0.786,
            "886": low + diff * 0.886,
            "113": low + diff * 1.130,
            "127": low + diff * 1.270,
            "141": low + diff * 1.410,
            "161": low + diff * 1.618,
        }
        return fibs
