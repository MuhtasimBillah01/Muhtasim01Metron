# Bot Config Page: আলটিমেট UI/UX ও আর্কিটেকচার আপডেট প্ল্যান

আপনার দেওয়া চমৎকার ফিডব্যাকগুলোর ওপর ভিত্তি করে আমি প্ল্যানটি নতুন করে সাজিয়েছি। এটি সম্পূর্ণ "1000% Modular", ফিউচার-প্রুফ এবং প্রপার র‍্যাম ম্যানেজমেন্ট (Memory Leak মুক্ত) মেইনটেইন করে তৈরি করা হবে।

---

## 🛠 Proposed Changes (বিস্তারিত আর্কিটেকচার ও ডেটা স্ট্রাকচার)

### ১. Timeframe ও Indicator Panel Re-architecture (TradingView Style)
**সমস্যা:** বর্তমানে টাইমফ্রেমগুলো (`1m`, `3m`, `1h` ইত্যাদি) বিশাল জায়গা দখল করে পাশাপাশি বসে আছে। আর `IndicatorSettingsPanel` চার্টের ওপর ভাসমান অবস্থায় ক্যান্ডেল ঢেকে দিচ্ছে।
**সমাধান (Modular & RAM Efficient):** 
- `InternalBotChart.jsx` এর টপ-টুলবার সম্পূর্ণ TradingView-এর মতো রি-ডিজাইন করা হবে।
- **Timeframe Dropdown:** সবগুলো টাইমফ্রেমকে একটি ড্রপডাউন মেনুতে (বা কমপ্যাক্ট ক্লিকেবল ডায়ালগে) ঢোকানো হবে। ইউজার শুধু অ্যাকটিভ টাইমফ্রেমটি দেখতে পাবেন (যেমন: **15m ⌄**)। এতে টুলবারের প্রচুর জায়গা বাঁচবে।
- **Indicator Modal:** টপ-বারে **"Indicators 𝑓x"** নামে একটি বাটন থাকবে। ক্লিক করলে চার্টের বাইরে একটি সুন্দর ব্লার-ব্যাকগ্রাউন্ড সহ Modal ওপেন হবে।
- **RAM Management:** এই Modal এবং Dropdown গুলো শুধুমাত্র ক্লিক করলেই রেন্ডার হবে (Lazy Rendering / Conditional Rendering)। বন্ধ থাকলে এগুলো RAM এর কোনো জায়গা নিবেকারি না, যা চার্টের পারফরম্যান্সকে একদম ল্যাগ-ফ্রি রাখবে।

#### [MODIFY] `frontend/src/components/InternalBotChart.jsx`
- Timeframes-এর ম্যাপ করা বাটনগুলো রিমুভ করে একটি কাস্টম `TimeframeSelector` (Dropdown) কম্পোনেন্ট যুক্ত করা।
- `IndicatorSettingsPanel` কে চার্টের ওপর থেকে সরিয়ে Modal-এ নিয়ে যাওয়া।

### ২. Price Scale (ডান পাশের প্রাইস দৃশ্যমান করা)
**সমস্যা:** চার্টের ডান পাশে ক্যান্ডেলের প্রাইস স্কেল (Price Axis) স্ক্রিনের বাইরে চলে গেছে।
**সমাধান:**
- Lightweight Charts এর অপশনে `rightPriceScale: { visible: true, borderVisible: false, autoScale: true }` যুক্ত করা।
- `flex-1 overflow-hidden` জাতীয় CSS কনফ্লিক্ট দূর করা, যাতে চার্টের ক্যানভাসটি প্যারেন্ট `div` এর ভেতরে সঠিকভাবে ফিট হয়। 

#### [MODIFY] `frontend/src/components/InternalBotChart.jsx`
- চার্টের কনফিগারেশন এবং ক্যানভাসের CSS রেস্ট্রিকশন আপডেট করা।

### ৩. Exchange Data Structure আপডেট (Exness, Kucoin, MEXC)
**সমস্যা:** Trading Symbol এবং Market Type আছে, কিন্তু Exchange সিলেক্ট করার কোনো অপশন নেই।
**সমাধান (Proper Data Structure):**
- `BotConfig.jsx` এর "Live Parameters" কার্ডে নতুন একটি "Exchange" ড্রপডাউন যোগ করা হবে।
- **Dynamic Mapping:** একটি স্মার্ট ডেটা স্ট্রাকচার ব্যবহার করা হবে:
  - Market Type "Crypto" হলে Exchange লিস্টে আসবে: **Binance, KuCoin, MEXC** (ডিফল্ট: Binance)।
  - Market Type "Forex" বা "Indices" হলে লিস্টে আসবে: **Exness, OANDA** (ডিফল্ট: Exness)।

#### [MODIFY] `frontend/src/pages/BotConfig.jsx`
- `exchange` স্টেট যুক্ত করা।
- `marketType` পরিবর্তনের সাথে সাথে `exchange` লিস্ট অটোমেটিক আপডেট হওয়ার লজিক (useEffect) লেখা। 
- `InternalBotChart` কম্পোনেন্টে প্রপস হিসেবে `exchange` ডেটা পাস করা।
