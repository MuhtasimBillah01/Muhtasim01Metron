import { useState, useEffect, useRef } from 'react';
import axios from 'axios';
import { WebSocketManager } from '../utils/WebSocketManager';

/**
 * useChartEngine Hook
 * Architecture Layer 2 & 4: DataStoreManager + SocketMultiplexer
 * Handles REST API initialization, WebSocket live stream, and Data Normalization.
 */
export function useChartEngine(symbol, marketType, timeframe, onInitData, onTick) {
  const [initialData, setInitialData] = useState([]);
  const [loading, setLoading] = useState(true);
  
  // chartRef holds the lightweight-charts series instance
  const chartSeriesRef = useRef(null);

  useEffect(() => {
    let unsubscribe = null;
    let isMounted = true;
    setLoading(true);
    setInitialData([]); // Clear previous data so we don't show old symbol's data on failure

    const initializeEngine = async () => {
      try {
        // Fetch Historical Data (250 candles chunk)
        const encodedSymbol = encodeURIComponent(symbol);
        const response = await axios.get(`http://127.0.0.1:8000/api/market/history?symbol=${encodedSymbol}&market=${marketType}&timeframe=${timeframe}&limit=250`);
        const history = response.data.data; // Backend returns { symbol: "...", data: [...] }
        
        // Normalize for Lightweight Charts { time, open, high, low, close }
        // Lightweight Charts expects time in seconds (UNIX timestamp)
        const formattedHistory = history.map(kline => {
          let t, o, h, l, c;
          // CCXT and MT5 return arrays [timestamp, open, high, low, close, volume]
          if (Array.isArray(kline)) {
            t = kline[0];
            o = kline[1];
            h = kline[2];
            l = kline[3];
            c = kline[4];
          } else {
            t = kline.timestamp || kline.t || Date.parse(kline.time);
            o = kline.open;
            h = kline.high;
            l = kline.low;
            c = kline.close;
          }

          return {
            time: Math.floor(t / 1000), 
            open: parseFloat(o),
            high: parseFloat(h),
            low: parseFloat(l),
            close: parseFloat(c),
          };
        });

        // Ensure time is uniquely ascending, remove duplicates just in case
        const uniqueHistory = [];
        let lastTime = 0;
        for (const item of formattedHistory) {
            if (item.time > lastTime) {
                uniqueHistory.push(item);
                lastTime = item.time;
            }
        }

        if (isMounted) {
          setInitialData(uniqueHistory);
          setLoading(false);
          
          if (onInitData) onInitData(uniqueHistory);

          // Once historical is loaded, connect WebSocket for Zero-Lag live updates
          const wsManager = WebSocketManager.getInstance();
          
          unsubscribe = wsManager.subscribe(symbol, marketType, timeframe, (wsData) => {
             // Handle Ping-Pong or other backend messages
             if (wsData.type === 'ping' || wsData.type === 'pong') return;
             
             // Handle Zero-Copy Float64Array Buffer from our backend
             let tick = null;
             
             if (wsData.buffer && wsData.buffer instanceof Float64Array) {
                const arr = wsData.buffer;
                tick = {
                    time: Math.floor(arr[0] / 1000), // Assuming backend sends ms or seconds. If already sec, omit /1000. Assuming ms.
                    open: arr[1],
                    high: arr[2],
                    low: arr[3],
                    close: arr[4],
                };
                // For seconds vs ms check
                if (arr[0] < 100000000000) tick.time = arr[0]; 
             }
             // Handle Legacy/External Raw kline data
             else if (wsData.e === 'kline' && wsData.k) {
                tick = {
                    time: Math.floor(wsData.k.t / 1000), // Start time of this candle
                    open: parseFloat(wsData.k.o),
                    high: parseFloat(wsData.k.h),
                    low: parseFloat(wsData.k.l),
                    close: parseFloat(wsData.k.c),
                };
             }

             if (tick && chartSeriesRef.current) {
                // RAM Efficient Circular Buffer happens under the hood of lightweight-charts
                // Calling update() will seamlessly transition the candle in real-time
                try {
                   chartSeriesRef.current.update(tick);
                   if (onTick) onTick(tick);
                } catch (e) {
                   console.error("Failed to update tick: ", e);
                }
             }
          });
        }
      } catch (err) {
        console.error("[ChartEngine] Error loading initialization data:", err);
        if (isMounted) setLoading(false);
      }
    };

    initializeEngine();

    return () => {
      isMounted = false;
      if (unsubscribe) unsubscribe();
    };
  }, [symbol, timeframe]);

  return { initialData, loading, chartSeriesRef };
}
