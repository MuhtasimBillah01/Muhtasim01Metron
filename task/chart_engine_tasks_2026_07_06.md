# Algorithmic Charting Engine Tasks

- [x] `lightweight-charts` প্যাকেজ ইন্সটল করা (User action required)
- [x] ফ্রন্টএন্ড লেয়ার আর্কিটেকচার সেটআপ (1000% Modular)
  - [x] `WebSocketManager.js` (Singleton & Ping-Pong)
  - [x] `ChartDataProvider.js` (API & WS bridging, Circular Buffer)
  - [x] `IndicatorEngine.js` (Web Worker for Indicators)
  - [x] `InternalBotChart.jsx` (UI Rendering & Session Toggle)
- [x] ব্যাকএন্ড মডিফিকেশন (`main.py`)
  - [x] WebSocket এন্ডপয়েন্টে ডায়নামিক টাইমফ্রেম (`kline_{timeframe}`) সাপোর্ট
  - [x] `/api/market/history` এন্ডপয়েন্ট (Limit 250 default, Chunking 1000)
- [x] `BotConfig.jsx` এ `InternalBotChart` ইন্টিগ্রেট করা
- [ ] টেস্টিং ও ভেরিফিকেশন (Zero-Lag, Memory Leak, Session Toggle)
