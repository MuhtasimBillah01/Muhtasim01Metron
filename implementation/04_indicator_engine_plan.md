# Enterprise-Grade Implementation Plan: Web Worker Indicator Engine (Phase 5)

**তারিখ:** ০৬ জুলাই, ২০২৬
**আর্কিটেকচার ফোকাস:** 1000% Modular, Non-Blocking, RAM Efficient, Future-Proof (Hedge Fund Standard)

---

## ১. কোর প্রবলেম ও Web Worker আর্কিটেকচার
সাধারণত React-এ প্রতি সেকেন্ডে ৩-৪ বার মার্কেট টিক (Tick) আসলে এবং তার উপর ভিত্তি করে SMC (Smart Money Concepts), Fibo বা Bollinger Bands ক্যালকুলেট করলে ব্রাউজারের **Main Thread (UI Thread)** জ্যাম হয়ে যায়। এর ফলে চার্ট ল্যাগ করে বা ফ্রিজ হয়ে যায়। 

**সমাধান (Zero-Lag Architecture):**
আমরা একটি ডেডিকেটেড **Web Worker (Background Thread)** তৈরি করব। 
1. React (Main Thread) শুধু চার্ট রেন্ডার করবে এবং ইউজারের ইনপুট নেবে।
2. Worker Thread (Background) সমস্ত ভারী গণিত (Math) ক্যালকুলেট করে শুধু রেজাল্টটা (Lines/Markers) React কে পাঠাবে। 

---

## ২. 1000% Modular Directory Structure
ভবিষ্যতে আপনি যদি AI প্রেডিকশন বা নতুন ২০০টা ইন্ডিকেটর যোগ করেন, তবুও পুরো প্রোজেক্টে হাত দিতে হবে না। আমরা **Strategy Design Pattern** ব্যবহার করব:

```text
src/
 ├── workers/
 │    ├── indicatorWorker.js       (The Main Dispatcher/Controller)
 │    ├── indicators/              (Individual Modular Indicator Files)
 │    │    ├── ema.js
 │    │    ├── bollinger.js
 │    │    ├── smc.js              (Order Blocks, FVG)
 │    │    └── fibonacci.js
 ├── hooks/
 │    ├── useIndicatorEngine.js    (React to Worker Bridge API)
 ├── components/
 │    ├── indicators/
 │    │    ├── IndicatorSettingsPanel.jsx (User Inputs UI)
```

---

## ৩. Memory & RAM Management (Strict Limits)
আপনার আগের নির্দেশনা অনুযায়ী, চার্ট এবং ইন্ডিকেটর ক্যালকুলেশনে **সর্বোচ্চ ১০০০ ক্যান্ডেল (1000 Candles)** মেমরিতে রাখা হবে।
* Worker এর ভেতরে আমরা একটি ফিক্সড সাইজ (Fixed-size Array) `OHLCV Buffer` রাখব।
* ১০০০ ক্যান্ডেলের বেশি ডেটা আসলে পুরোনো ডেটা অটোমেটিক `shift()` (Pop) হয়ে যাবে। এতে ব্রাউজার র‍্যাম ২-৩ মেগাবাইটের বেশি ক্রস করবে ক্রস করবে না।

---

## ৪. Message Passing Interface (MPI Protocol)
Main Thread এবং Worker Thread এর মধ্যে ডেটা আদান-প্রদান হবে অত্যন্ত স্ট্রাকচারড ইভেন্ট প্রোটোকলের মাধ্যমে:

* **Event `INIT_DATA`:** চার্ট লোড হওয়ার সময় ২৫০ ক্যান্ডেল একবারে Worker-এ যাবে। (Full O(N) Calculation)
* **Event `TICK_UPDATE`:** লাইভ মার্কেট থেকে প্রতি সেকেন্ডে আসা সিঙ্গেল ক্যান্ডেল। Worker পুরো ডেটা রি-ক্যালকুলেট না করে শুধুমাত্র লাস্ট ক্যান্ডেলের ভ্যালু (O(1) Complexity) ক্যালকুলেট করে চার্টে পাঠাবে।
* **Event `CONFIG_CHANGE`:** ইউজার যখন `Settings Panel` থেকে EMA এর মান ৯ থেকে ২১ করবে, তখন Worker শুধু ওই নির্দিষ্ট ইন্ডিকেটরটি রি-ক্যালকুলেট করবে।

---

## ৫. Dynamic Indicator Configuration State
ইউজার UI থেকে যেকোনো ইন্ডিকেটরের প্যারামিটার ডায়নামিক ভাবে পরিবর্তন করতে পারবে।
```json
{
  "EMA": { "enabled": true, "fast": 9, "slow": 21 },
  "SMC": { "enabled": true, "volume_threshold": 1.5, "lookback": 50 },
  "Bollinger": { "enabled": false, "period": 20, "std_dev": 2 }
}
```
**UI/UX:** চার্টের ডান পাশে বা উপরে একটি গ্লাস-মর্ফিজম (Glassmorphism) প্যানেল থাকবে, যেখানে টগল (Toggle) সুইচ এবং ইনপুট ফিল্ড থাকবে।

---

## ৬. Chart Integration (Lightweight Charts)
Worker থেকে আসা ক্যালকুলেটেড ডেটাগুলো চার্টে রেন্ডার করার জন্য `useIndicatorEngine` হুকটি সরাসরি `lightweight-charts` এর ইনস্ট্যান্স ব্যবহার করবে:
* **EMA/Bollinger:** `addLineSeries()` ব্যবহার করে লাইভ লাইন ড্র করা হবে।
* **SMC (Order Blocks / FVG):** `setMarkers()` অথবা `addAreaSeries()` ব্যবহার করে চার্টের উপর বক্স/সিগন্যাল মার্ক করা হবে।
