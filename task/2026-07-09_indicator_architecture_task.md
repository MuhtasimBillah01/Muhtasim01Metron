# টাস্ক চেকলিস্ট: ইউনিফাইড ইনডিকেটর ইঞ্জিন আর্কিটেকচার

**লক্ষ্য:** 1000% মডুলার, জিরো-কপি এবং ডুয়াল-লেয়ার (Layer 10 Backend ও Layer 17 Frontend) ইনডিকেটর আর্কিটেকচার তৈরি করা।

## ফেজ ১: ব্যাকএন্ড কোর ইনফ্রাস্ট্রাকচার (Layer 10 - Python)
- `[x]` তৈরি করা: `ta_smc_engine/core/base_indicator.py` (অ্যাবস্ট্রাক্ট বেস ক্লাস)
- `[x]` তৈরি করা: `ta_smc_engine/core/indicator_factory.py` (সিঙ্গেলটন রেজিস্ট্রি ও ডেকোরেটর)
- `[x]` তৈরি করা: `ta_smc_engine/core/ring_buffer.py` (O(1) মেমোরি ম্যানেজার, `numpy` ব্যবহার করে)
- `[x]` তৈরি করা: `ta_smc_engine/core/math_utils.py` (Numba `@jit` অপটিমাইজড ম্যাথ ফাংশন)

## ফেজ ২: ব্যাকএন্ড ফার্স্ট-ব্যাচ ইনডিকেটর (Layer 10 - Python)
- `[x]` ফোল্ডার স্ট্রাকচার বানানো (`indicators/trend`, `indicators/momentum`, `indicators/volume`)
- `[x]` অটো-ডিসকভারির জন্য `indicators/__init__.py` তৈরি করা
- `[x]` ইমপ্লিমেন্ট করা: `indicators/trend/sma.py` (প্রুফ অফ কনসেপ্ট)
- `[x]` ইমপ্লিমেন্ট করা: `indicators/trend/ema.py` (EMA ও EMA Cross)
- `[x]` ইমপ্লিমেন্ট করা: `indicators/momentum/rsi.py`
- `[x]` ইমপ্লিমেন্ট করা: `indicators/volume/vwap.py`

## ফেজ ৩: ফ্রন্টএন্ড কোর ইনফ্রাস্ট্রাকচার (Layer 17 - JS Web Workers)
- `[x]` তৈরি করা: `frontend/src/workers/core/indicatorRegistry.js` (ডাইনামিক ম্যাপ রেজিস্ট্রি)
- `[x]` তৈরি করা: `frontend/src/workers/core/typedArrayMath.js` (`Float64Array` এর ম্যাথ ফাংশন)
- `[x]` তৈরি করা: `frontend/src/workers/indicatorWorker.js` (মেইন কন্ট্রোলার ও মেসেজ হ্যান্ডলার)

## ফেজ ৪: ফ্রন্টএন্ড ফার্স্ট-ব্যাচ ইনডিকেটর (Layer 17 - JS)
- `[x]` ইমপ্লিমেন্ট করা: `workers/indicators/trend/sma.js`
- `[x]` ইমপ্লিমেন্ট করা: `workers/indicators/trend/ema.js`
- `[x]` ইমপ্লিমেন্ট করা: `workers/indicators/momentum/rsi.js`
- `[x]` ইমপ্লিমেন্ট করা: `workers/indicators/volume/vwap.js`

## ফেজ ৫: মাল্টি-টাইমফ্রেম (MTF) ও ইউজার-ড্রিভেন ডাইনামিক ইঞ্জিন
- `[x]` **Bot Configuration Page (`/create-bot`)** এ MTF ইনপুট (Start, End, Interval) তৈরি করা
- `[x]` **Main Trading Terminal (`/chart`)** এর ডানপাশের সাইডবারে MTF ইনপুট তৈরি করা
- `[x]` ব্যাকএন্ডে "Best Time Interval" সাজেশন অ্যালগরিদম (ATR ভিত্তিক) ইমপ্লিমেন্ট করা
- `[x]` ডাইনামিক আর্গুমেন্ট রিসিভ করার জন্য `timeframe_aggregator.py` তৈরি করা
- `[x]` কোনো লুপ ছাড়া ভেক্টরাইজড উপায়ে 1m থেকে ইউজারের দেওয়া টাইমফ্রেমে ডেটা কনভার্ট করা
- `[x]` ডাইনামিক MTF প্যারামিটারগুলো মেইন বট ইঞ্জিনের সাথে কানেক্ট করা

## ফেজ ৬: ভেরিফিকেশন ও টেস্টিং
- `[x]` ব্যাকএন্ডে ১০,০০০ কন্টিনিউয়াস টিক পুশ করে মেমোরি প্রোফাইলিং স্ক্রিপ্ট রান করা (GC Pause চেক করা)
- `[x]` ফ্রন্টএন্ডে Web Worker কানেক্ট করে রিঅ্যাক্ট চার্টে 60 FPS পারফরম্যান্স চেক করা
- `[x]` আমাদের তৈরি করা EMA/RSI এর ভ্যালু TradingView-এর ভ্যালুর সাথে হুবহু মিলছে কি না তা চেক করা
