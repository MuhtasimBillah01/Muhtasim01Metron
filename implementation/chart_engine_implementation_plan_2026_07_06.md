# Advanced Implementation Architecture: Algorithmic Charting Engine (Final Enterprise Grade)

আপনার দেওয়া অত্যন্ত লজিক্যাল ফিডব্যাক (Forex vs Crypto Session) অনুযায়ী আমি সিস্টেমের আর্কিটেকচারকে **1000% মডুলার এবং ফাইনাল এন্টারপ্রাইজ গ্রেড** এ উন্নীত করেছি। এটি এখন যেকোনো প্রফেশনাল হেজ ফান্ড (Hedge Fund) বা ইনস্টিটিউশনাল ট্রেডিং ড্যাশবোর্ডের সমতুল্য।

---

## ১. 1000% Modular & RAM Efficient Data Structure
* **Separation of Concerns (SoC) - 4 Pillar Architecture:** 
  1. `ChartRenderer` (শুধুমাত্র Lightweight Charts রেন্ডার করবে)
  2. `DataStoreManager` (শুধু ডেটা হোল্ড করবে এবং RAM ম্যানেজ করবে)
  3. `IndicatorEngine` (Web Worker ব্যবহার করে ক্যালকুলেশন করবে)
  4. `SocketMultiplexer` (ব্যাকএন্ড থেকে ডেটা আনবে)
* **RAM Management Data Structure (Circular Buffer):** 
  ফ্রন্টএন্ডে ব্রাউজার মেমরি লিমিটে রাখার জন্য আমরা **Fixed-Size Circular Array / Queue** ডেটা স্ট্রাকচার ব্যবহার করব। চার্টে ম্যাক্সিমাম নির্দিষ্ট সংখ্যক ক্যান্ডেল (যেমন: ২০০০) মেমরিতে রাখা হবে। নতুন ক্যান্ডেল আসলে পুরোনো ডেটা RAM থেকে অটোমেটিক ড্রপ (Pop/Dequeue) হয়ে যাবে।
* **Infinite Scroll (Strict Chunk Limit):** 
  চার্ট লোড হওয়ার সময় ২৫০ ক্যান্ডেল আসবে। এরপর ইউজার পেছনের হিস্ট্রি দেখতে বামে স্ক্রল করলে, **সর্বোচ্চ ১০০০ ক্যান্ডেলের একটি চাঙ্ক (Chunk)** ফেচ করা হবে।

---

## ২. Advanced Market Session & Killzones Manager (Forex vs Crypto)
আপনার ইনস্ট্রাকশন অনুযায়ী, আমরা একটি আলাদা `SessionManager` মডিউল তৈরি করব যা মার্কেট অনুযায়ী চার্টের বিহেভিয়ার (Behavior) চেঞ্জ করবে:

* **Forex Market Sessions (Dynamic Routing):** 
  ফরেক্স পেয়ারের (যেমন: EURUSD) জন্য স্বয়ংক্রিয়ভাবে মার্কেট সেশন চালু হবে। ইউজার চাইলে **Asian, London, এবং New York (NY)** সেশনের সময়কাল (Time) ইনপুট দিতে পারবে। চার্টের ব্যাকগ্রাউন্ডে নির্দিষ্ট সেশনের (বা Killzone-এর) সময়টুকু আলাদা রঙে হাইলাইট (Highlight) করা থাকবে। ফরেক্সের উইকেন্ড (শনি-রবিবার) গ্যাপগুলো চার্ট অটোমেটিক রিমুভ করে স্মুথ ভিউ দেবে।
* **Crypto Market (24/7 Continuous):** 
  ক্রিপ্টো পেয়ারের (যেমন: BTCUSDT) জন্য ডিফল্টভাবে 24/7 ইঞ্জিন চালু থাকবে। এখানে কোনো গ্যাপ, উইকেন্ড বা সেশন হাইলাইট থাকবে কাম (ইউজার নিজে অন না করলে)। ডেটা কন্টিনিউয়াসলি রেন্ডার হবে।

---

## ৩. Dynamic User Input for Indicators
ইন্ডিকেটর সেকশনে সব লজিকের ভ্যালু ডিফল্টভাবে সেট করা থাকবে, কিন্তু ইউজার চাইলে UI থেকে ইনপুট দিয়ে সেগুলো সম্পূর্ণ **ডায়নামিক (Dynamic)** ভাবে পরিবর্তন করতে পারবে।

* **Bollinger Bands:** Default (Length: 20, Multiplier: 2.0) ➜ *User Input Enabled*
* **EMA Cross:** Default (Fast: 9, Slow: 29) ➜ *User Input Enabled*
* **Auto Fibo:** Default (Lookback: 100) ➜ *User Input Enabled*
* **Auto Trend / Support & Resistance:** Default (Pivot Length: 15) ➜ *User Input Enabled*
* **Super Trend:** Default (ATR Period: 10, Multiplier: 3.0) ➜ *User Input Enabled*
* **SMC (Smart Money Concepts):** OB/FVG Default (Volume Threshold: 1.5, Lookback: 50) ➜ *User Input Enabled*

*আর্কিটেকচার:* এই ইনপুট ডেটাগুলো একটি সেন্ট্রাল `IndicatorConfigState` এ স্টোর করা থাকবে। ইউজার ইনপুট চেঞ্জ করার সাথে সাথেই ব্যাকগ্রাউন্ডের Web Worker নতুন ভ্যালু দিয়ে ক্যালকুলেট করে জিরো-ল্যাগে চার্টে আপডেট করবে।

---

## ৪. Multi-Layer Memory Leak Prevention (1000% Secured)
মেমরি লিক ঠেকাতে আমরা ৪টি শক্তিশালী লেয়ার তৈরি করছি:
১. **Layer 1 (Canvas Garbage Collection):** React এর `useEffect` আনমাউন্ট ফেজে `chart.remove()` কল করে WebGL/Canvas ডেস্ট্রয় করা।
২. **Layer 2 (Singleton WS Manager):** ডুপ্লিকেট কানেকশন এড়ানোর জন্য ফ্রন্টএন্ডে `WebSocketManager` ক্লাস (Multiplexing)।
৩. **Layer 3 (Heartbeat & Ping-Pong):** প্রতি ২০ সেকেন্ডে পিং-পং। কানেকশন ড্রপ হলে Exponential Backoff পদ্ধতিতে অটো-রিকানেক্ট।
৪. **Layer 4 (Backend Connection Pool):** ব্যাকএন্ডে `FastAPI ConnectionManager` ডেড কানেকশন ফোর্স-ক্লোজ করবে।

---

## ৫. Multi-Timeframe (MTF) Routing
* **Supported Timeframes:** `1m, 3m, 5m, 15m, 30m, 1h, 4h, 6h, 1d`
* **Data Flush Logic:** ইউজার যখন টাইমফ্রেম চেঞ্জ করবে, তখন ফ্রন্টএন্ডের RAM থেকে আগের টাইমফ্রেমের ডেটা ফ্লাশ (Flush/Clear) করে দেওয়া হবে এবং নতুন টাইমফ্রেমের ২৫০ ক্যান্ডেল ফেচ করে নতুন WebSocket চ্যানেল সাবস্ক্রাইব করা হবে।
