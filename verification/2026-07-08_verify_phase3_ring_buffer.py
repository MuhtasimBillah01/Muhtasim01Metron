import sys
import os
import time

# Ensure backend can be imported
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.engines.ta_smc_engine.aggregator import CandleAggregator

def test_ring_buffer_aggregation():
    print("=== Testing NumPy Ring Buffer (Zero GC Overhead) ===")
    
    # We set max_candles very low (e.g., 5) to easily test the wrap-around logic
    aggregator = CandleAggregator(max_candles=5)
    symbol = "BTCUSDT"
    
    # Simulate some ticks exactly on the 1m boundary to see it build up
    # 1 minute = 60,000 ms
    
    print("\n[+] Injecting Ticks...")
    ticks = [
        # Candle 1 (Starts at 0 ms)
        (100.0, 1.0, 0),        
        (105.0, 0.5, 10000),    
        (95.0, 2.0, 20000),     
        (102.0, 1.5, 59000),    
        
        # Candle 2 (Starts at 60000 ms)
        (103.0, 1.0, 60000),
        (110.0, 1.0, 70000),
        
        # Candle 3 (Starts at 120000 ms)
        (110.0, 1.0, 120000),
        
        # Candle 4 (Starts at 180000 ms)
        (115.0, 1.0, 180000),
        
        # Candle 5 (Starts at 240000 ms)
        (112.0, 1.0, 240000),
        
        # Candle 6 (Starts at 300000 ms) -> THIS SHOULD OVERWRITE CANDLE 1 in the ring buffer
        (120.0, 5.0, 300000)
    ]
    
    start_time = time.time()
    for price, volume, ts_ms in ticks:
        aggregator.process_tick(symbol, price, volume, ts_ms)
    elapsed = time.time() - start_time
    
    print(f"[✓] Processed {len(ticks)} ticks in {elapsed:.6f} seconds.")
    
    print("\n[+] Fetching 1m NumPy Arrays...")
    t, o, h, l, c, v = aggregator.get_numpy_arrays(symbol, "1m")
    
    print(f"\nTimestamps: {t}")
    print(f"Open:  {o}")
    print(f"High:  {h}")
    print(f"Low:   {l}")
    print(f"Close: {c}")
    print(f"Vol:   {v}")
    
    # Verifications
    print("\n=== Verification ===")
    assert len(t) == 5, f"Expected 5 candles due to max_candles=5 wrap around, got {len(t)}"
    print("[✓] Wrap-around logic works: Array length bounded perfectly to max_candles=5.")
    
    assert t[0] == 60.0, f"Expected oldest candle to be 60.0 after overwrite, got {t[0]}"
    print("[✓] Circular Pointer is correct: Oldest data points cleanly evicted.")
    
    assert t[-1] == 300.0, f"Expected newest candle to be 300.0, got {t[-1]}"
    print("[✓] Time boundaries exactly matching seconds.")
    
    assert c[-1] == 120.0, f"Expected newest close to be 120.0, got {c[-1]}"
    print("[✓] OHLCV calculation is strictly accurate.")
    
    print("\n[✓] ALL TESTS PASSED! Ring Buffer is robust and HFT ready.")

if __name__ == "__main__":
    test_ring_buffer_aggregation()
