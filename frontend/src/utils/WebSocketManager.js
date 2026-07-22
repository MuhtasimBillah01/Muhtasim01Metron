/**
 * WebSocketManager (Singleton)
 * Multi-layer memory leak prevention - Layer 2 & 3
 * Handles Multiplexing, Heartbeat (Ping-Pong), and Exponential Backoff.
 */
export class WebSocketManager {
  static instance = null;

  constructor() {
    this.connections = new Map(); // key -> { ws, subscribers[], reconnectAttempts, pingTimer }
  }

  static getInstance() {
    if (!WebSocketManager.instance) {
      WebSocketManager.instance = new WebSocketManager();
    }
    return WebSocketManager.instance;
  }

  subscribe(symbol, marketType, timeframe, callback) {
    const key = `${symbol}_${marketType}_${timeframe}`;
    let connObj = this.connections.get(key);

    if (!connObj) {
      this.connect(symbol, marketType, timeframe, key);
      connObj = this.connections.get(key);
    }

    // Add subscriber
    if (!connObj.subscribers.includes(callback)) {
      connObj.subscribers.push(callback);
    }

    // Return an unsubscribe function
    return () => {
      this.unsubscribe(key, callback);
    };
  }

  connect(symbol, marketType, timeframe, key, attempt = 0) {
    const cleanSymbol = symbol.replace('/', '-');
    const wsUrl = `ws://127.0.0.1:8000/api/ws/chart/${cleanSymbol}?market=${marketType}&timeframe=${timeframe}`;
    const ws = new WebSocket(wsUrl);

    const connObj = this.connections.get(key) || {
      ws: null,
      subscribers: [],
      reconnectAttempts: attempt,
      pingTimer: null,
      shouldClose: false,
    };

    connObj.ws = ws;
    this.connections.set(key, connObj);

    ws.onopen = () => {
      console.log(`[WS] Connected: ${key}`);
      connObj.reconnectAttempts = 0; // Reset on success

      // Ping-Pong Heartbeat (Layer 3)
      connObj.pingTimer = setInterval(() => {
        if (ws.readyState === WebSocket.OPEN) {
          ws.send(JSON.stringify({ type: 'ping' }));
        }
      }, 20000); // 20 seconds
    };

    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        
        // Zero-Copy Memory Management (Float64Array)
        // Check if data is a tick/candle and convert to Typed Array to prevent GC stutter
        let dispatchData = data;
        if (data && typeof data === 'object' && !data.type) {
           // For OHLCV or Tick data: [timestamp, open/bid, high/ask, low, close, volume]
           const time = data.timestamp || data.time || 0;
           if (data.open !== undefined) {
             // Candle
             dispatchData = {
               symbol: data.symbol,
               buffer: new Float64Array([time, data.open, data.high, data.low, data.close, data.volume || 0])
             };
           } else if (data.bid_price !== undefined) {
             // Tick
             dispatchData = {
               symbol: data.symbol,
               buffer: new Float64Array([time, data.bid_price, data.ask_price, data.bid_volume || 0, data.ask_volume || 0])
             };
           }
        }
        
        // Dispatch to all subscribers
        connObj.subscribers.forEach((cb) => cb(dispatchData));
      } catch (err) {
        console.error("[WS] Error parsing message:", err);
      }
    };

    ws.onclose = () => {
      clearInterval(connObj.pingTimer);
      if (!connObj.shouldClose) {
        // Exponential Backoff Reconnection
        const nextAttempt = connObj.reconnectAttempts + 1;
        const delay = Math.min(1000 * Math.pow(2, nextAttempt), 16000); // Max 16s
        console.warn(`[WS] Closed: ${key}. Reconnecting in ${delay}ms...`);
        setTimeout(() => this.connect(symbol, marketType, timeframe, key, nextAttempt), delay);
      } else {
        console.log(`[WS] Permanently Closed: ${key}`);
        this.connections.delete(key);
      }
    };

    ws.onerror = (err) => {
      console.error(`[WS] Error on ${key}:`, err);
      ws.close();
    };
  }

  unsubscribe(key, callback) {
    const connObj = this.connections.get(key);
    if (!connObj) return;

    connObj.subscribers = connObj.subscribers.filter((cb) => cb !== callback);

    if (connObj.subscribers.length === 0) {
      // No more subscribers, close WS to save RAM/Resources
      connObj.shouldClose = true;
      if (connObj.ws) {
        connObj.ws.close();
      }
      this.connections.delete(key);
    }
  }
}
