# আর্কিটেকচার ডিজাইন ডকুমেন্ট: এন্টারপ্রাইজ ইউনিফাইড ইনডিকেটর ইঞ্জিন (v2.0)

**স্ট্যাটাস (Status):** পর্যালোচনার অপেক্ষায় (Pending Review)  
**লেখক (Author):** MetronTrader সিস্টেম আর্কিটেকচার টিম  
**লক্ষ্য (Goal):** 17-Layer সিস্টেম জুড়ে টেকনিক্যাল ইনডিকেটরগুলোর (EMA, SMA, VWAP, MACD, RSI, Bollinger, SuperTrend, Fibonacci, MTF) জন্য একটি অত্যন্ত শক্তিশালী, ভবিষ্যৎ-প্রুফ, Zero-Copy এবং 1000% মডুলার আর্কিটেকচার ডিজাইন করা।

---

## ১. এক্সিকিউটিভ সামারি ও আর্কিটেকচারাল প্যারাডাইম

আমাদের 17-Layer Architecture-এর নিয়ম খুব কঠোরভাবে মেনে চলার জন্য ইনডিকেটর ক্যালকুলেশন ইঞ্জিনটি দুটি ভিন্ন লেয়ারে কাজ করবে:
* **Layer 10 (TA & SMC Engine - Python):** এটি একটি পিওর ম্যাথমেটিক্যাল ক্যালকুলেশন ইঞ্জিন। এটি সরাসরি মেমোরি-ম্যাপড ভেক্টর অপারেশন ব্যবহার করবে এবং Layer 11/12 (Bot/Strategy Engine) কে "কাঁচামাল" বা সিগন্যাল সাপ্লাই দেবে।
* **Layer 17 (Frontend Workers - JavaScript):** এটি একটি ডেডিকেটেড ভিজ্যুয়াল রেন্ডারিং ইঞ্জিন। চার্টে ইনডিকেটর আঁকার জন্য এটি Web Worker ব্যবহার করে ব্যাকগ্রাউন্ডে ক্যালকুলেট করবে, যাতে রিঅ্যাক্ট (React) মেইন থ্রেডে 0ms লোড পড়ে।

**কোর থিম:** 100% Modularity (Strategy ও Factory Pattern), Zero-Copy Data Passing এবং Strict Memory Bounding (Ring Buffer)।

---

## ২. লেয়ার ১০: ব্যাকএন্ড আর্কিটেকচার (Python)

HFT (High-Frequency Trading) গ্রেড পারফরম্যান্স পাওয়ার জন্য লাইভ মার্কেট ডেটায় যেকোনো ধরনের ডাইনামিক অ্যারে (যেমন: `list.append()`) বা সাধারণ Pandas DataFrame ব্যবহার করা সম্পূর্ণ নিষিদ্ধ।

### ২.১ ডেটা স্ট্রাকচার ও র‍্যাম ম্যানেজমেন্ট (RAM Management)
* **Zero-Copy Memory (Numpy):** ডেটা স্টোর করার জন্য `numpy.ndarray` (`dtype=np.float64`) ব্যবহার করা হবে। এটি সি-ল্যাঙ্গুয়েজের মতো মেমোরি ব্যবহার করে।
* **Numpy Ring Buffer:** আমরা ফিক্সড সাইজের (যেমন: ১০,০০০ ক্যান্ডেল) Ring Buffer ব্যবহার করব। নতুন টিক আসলে পুরনো ডেটা নিজে থেকেই মুছে যাবে। ফলে লাইভ মার্কেটে Garbage Collection (GC) ল্যাগ হবে না।
* **Vectorization (Numba JIT):** ইনডিকেটরের লজিকে `@jit(nopython=True)` ডেকোরেটর ব্যবহার করা হবে, যা পাইথন কোডকে সরাসরি মেশিন কোডে রূপান্তর করে রান করবে (Execution time < 0.1 ms)।

### ২.২ ডিজাইন প্যাটার্ন ও ক্লাস স্ট্রাকচার
আমরা **Strategy Pattern** এবং **Singleton Registry Factory** ব্যবহার করব।
যেকোনো নতুন ইনডিকেটর যুক্ত করার সময় আমরা শুধু `BaseIndicator` ক্লাসকে ইনহেরিট করে একটি নতুন ক্লাস বানাবো এবং `@IndicatorFactory.register("EMA_CROSS")` ডেকোরেটর ব্যবহার করব। ফলে মেইন ইঞ্জিনকে কোনো কোড চেঞ্জ করতে হবে না।

### ২.৩ 1000% মডুলার ফাইল স্ট্রাকচার 
```text
backend/engines/ta_smc_engine/
│
├── core/
│   ├── base_indicator.py       # [ABC] মেইন বেস ক্লাস
│   ├── indicator_factory.py    # [Singleton] ডাইনামিক্যালি ইনডিকেটর কল করার ইঞ্জিন
│   ├── ring_buffer.py          # [Memory] O(1) স্পিড মেমোরি ম্যানেজার
│   └── math_utils.py           # [JIT] Numba কম্পাইলড ম্যাথ ফাংশন
│
├── indicators/
│   ├── __init__.py             # সব ইনডিকেটর অটো-রেজিস্টার করবে
│   ├── trend/
│   │   ├── ema.py              # EMA & EMA Cross
│   │   ├── sma.py              # Simple Moving Average
│   │   ├── macd.py             # MACD
│   │   └── super_trend.py      # SuperTrend 
│   ├── momentum/
│   │   ├── rsi.py              # RSI
│   │   └── bollinger_bands.py  # Volatility Bands
│   └── volume/
│   │   └── vwap.py             # Volume Weighted Average Price
│   └── price_action/
│       └── fibonacci.py        # Dynamic Fib Retracement
│
└── mtf_engine/
    └── timeframe_aggregator.py # 1m -> 15m/4H রোল-আপ (লুপ ছাড়া)
```

---

## ৩. লেয়ার ১৭: ফ্রন্টএন্ড আর্কিটেকচার (JS Web Workers)

রিঅ্যাক্ট (React) চার্টে 60 FPS (Frames Per Second) স্পিড ধরে রাখতে জাভাস্ক্রিপ্টের Single-Threaded নেচারকে পুরোপুরি বাইপাস করতে হবে।

### ৩.১ ডেটা স্ট্রাকচার ও অফলোডিং
* **Float64Array (Typed Arrays):** সাধারণ `Array []` এর বদলে আমরা `Float64Array` ব্যবহার করব। এটি ব্রাউজারের RAM ব্যবহার প্রায় ৬৫% কমাবে।
* **Transferable Objects:** Web Worker ব্যাকগ্রাউন্ডে ক্যালকুলেট করে শুধু ফাইনাল `Float64Array.buffer` টি রিঅ্যাক্টকে পাঠাবে (Zero-copy clone)।

### ৩.২ ফ্রন্টএন্ড ওয়ার্কার স্ট্রাকচার
```text
frontend/src/workers/
│
├── indicatorWorker.js          # মেইন কন্ট্রোলার (Factory Coordinator)
├── core/
│   ├── indicatorRegistry.js    # ডাইনামিক রেজিস্ট্রি ম্যাপ
│   └── typedArrayMath.js       # Float64Array এর জন্য ফাস্ট ম্যাথ ফাংশন
│
└── indicators/
    ├── trend/ema.js
    ├── trend/sma.js
    ├── momentum/rsi.js
    ├── momentum/bollinger.js
    └── volume/vwap.js
```

---

## ৪. মাল্টি-টাইমফ্রেম (MTF) ও ইউজার-ড্রিভেন ডাইনামিক ইঞ্জিন

একটি প্রফেশনাল বট কখনোই শুধু 1m চার্টের ওপর বেস করে কাজ করে না। আমাদের সিস্টেমটি ট্রেডিং ভিউয়ের মতো হার্ডকোডেড (15m বা 4H) টাইমফ্রেমের বদলে ইউজারের ইনপুট দিয়ে ডাইনামিক্যালি চলবে।

### ৪.১ ডাইনামিক ইউজার ইনপুট ও পেজ লেআউট
ফ্রন্টএন্ডে ইউজারকে ৩টি ইনপুট দেওয়ার অপশন দেওয়া হবে:
1. **Analysis Start Time** (যেমন: গতকাল সকাল ১০টা)
2. **Analysis End Time** (যেমন: বর্তমান সময়)
3. **Time Interval for Trade** (যেমন: 5m, 15m, 45m).

এই সেটিংসগুলো দুটি নির্দিষ্ট পেজে থাকবে:
* **The Bot Configuration Page (`/create-bot`):** অটো-বট ডেপ্লয় করার আগে ইউজার এখান থেকে সেফ টাইমফ্রেম সিলেক্ট করতে পারবে।
* **The Main Trading Terminal (`/chart`):** ম্যানুয়াল ট্রেডারদের জন্য চার্টের ডানদিকের সাইডবারে (Right-sidebar) এটি থাকবে।

### ৪.২ AI-Driven "Best Time Interval" সাজেশন
ইউজারের দেওয়া Start/End টাইমের ভেতরের ভোলাটিলিটি (ATR) এবং ভলিউম ক্যালকুলেট করে আমাদের ইঞ্জিন একটি **"Best Time Interval"** সাজেস্ট করবে (যেমন: "বর্তমানের নয়েজ এড়াতে 15m টাইমফ্রেম ব্যবহার করা উচিত")।

### ৪.৩ ব্যাকএন্ড এগ্রিগেশন (O(1) Time)
`timeframe_aggregator.py` ফাইলটি Layer 6 থেকে 1m এর রিং-বাফার নিয়ে ভেক্টরাইজড ম্যাথের মাধ্যমে রিয়েল-টাইমে ইউজারের দেওয়া কাস্টম টাইমফ্রেমে (যেমন 45m) ডাটা জেনারেট করবে। ডাটাবেসে কোনো `GROUP BY` কোয়েরি হিট করা হবে না।

---

## ৫. ফল্ট টলারেন্স ও এক্সেপশন হ্যান্ডেলিং (সার্কিট ব্রেকার)

* **NaN/Inf হ্যান্ডেলিং:** ব্রোকার থেকে কোনো করাপ্টেড ডেটা আসলে বা জিরো দিয়ে ভাগ (Division by zero) হওয়ার পরিস্থিতি তৈরি হলে, আমাদের `BaseIndicator` সেই এরর (NaN) ক্যাচ করে ডেটা ড্রপ করে দেবে, সিস্টেম ক্র্যাশ করবে না।
* **Memory Leak ঠেকানো:** ফিক্সড সাইজের Ring Buffer এবং Typed Array ব্যবহার করার কারণে সিস্টেম ৫ দিন একটানা চললেও র‍্যাম ওভারফ্লো (Overflow) করবে না।

---

## ❓ User Review Required & Open Questions

> [!IMPORTANT]
> **Architecture Approval (Enterprise Standard):**
> আমি পুরো প্ল্যানটি বাংলায় অনুবাদ করে দিয়েছি। এখানে 17-Layer Architecture, Zero-Copy Memory, Factory Pattern এবং আপনার দেওয়া MTF সাজেশন ইঞ্জিন বিস্তারিতভাবে তুলে ধরা হয়েছে। 
>
> ১. এই আর্কিটেকচারটি কি এখন আপনার 1000% Modular এক্সপেক্টেশনের সাথে পুরোপুরি ম্যাচ করছে? 
> ২. আপনি অ্যাপ্রুভ করলে আমি সর্বপ্রথম ব্যাকএন্ডের `ta_smc_engine/core` ফোল্ডারে `base_indicator.py` এবং `indicator_factory.py` ফাইলগুলো তৈরি করে **Phase 1** এর কাজ শুরু করব।
