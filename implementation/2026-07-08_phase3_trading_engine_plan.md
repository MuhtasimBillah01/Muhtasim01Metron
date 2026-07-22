# Phase 3 (Layer 6): The Apex HFT OHLCV Aggregator (Zero Data Loss Architecture)

## 👑 The Ultimate Architectural Paradigm
সাধারণ Pub/Sub এবং Python `deque` দিয়ে কাজ চালালে ফ্রিকোয়েন্সি স্পাইকের সময় ডেটা লস এবং GC (Garbage Collection) পজ (Pause) হবেই। আপনার "kono information requirements jno bad na pore" এবং "Proper RAM Management" রুলকে ১০০% গ্যারান্টি দিতে আমরা **"Zero Data Loss & Zero Allocation"** আর্কিটেকচারে শিফট করছি।

যেহেতু কাজটি অনেক বড় এবং কমপ্লেক্স, আপনার নির্দেশ অনুযায়ী আমরা এটিকে ছোট ছোট **Sub-Phases** এ ভাগ করে ধাপে ধাপে ইমপ্লিমেন্ট করবো। একটি ফেজ ১০০% টেস্ট না করে পরবর্তী ফেজে যাবো না।

## 🚀 The Apex-Level Upgrades (Why this is the Absolute Best Way)

### ১. Zero Data Loss: Redis Streams (Pub/Sub is Dead)
- **Problem:** Redis Pub/Sub-এ কোনো ডেটা সেভ থাকে না। Aggregator ১ সেকেন্ডের জন্য ডিসকানেক্ট হলে সেই ১ সেকেন্ডের টিক চিরতরে হারিয়ে যাবে।
- **Solution (1000% Professional):** আমরা Pub/Sub বাদ দিয়ে **Redis Streams (XADD/XREAD)** এবং **Consumer Groups** ব্যবহার করবো। এতে Aggregator ক্র্যাশ করে রিস্টার্ট হলেও সে ঠিক যেখান থেকে ডিসকানেক্ট হয়েছিল, সেখান থেকেই ডেটা রিড করবে। একটি টিক ডেটাও কোনোদিন হারাবে না।

### ২. Proper RAM Management: Pre-allocated NumPy Ring Buffer (No GC Pauses)
- **Problem:** `aggregator.py` বর্তমানে `collections.deque`-এর ভেতর Python Dictionary (`{t:.., o:.., c:..}`) রাখছে। হাজার হাজার সিম্বলের জন্য এটি প্রচুর Memory Fragmentation এবং Garbage Collection পজ তৈরি করবে। 
- **Solution (HFT Standard):** আমরা Dictionary-র বদলে **Pre-allocated 2D NumPy Ring Buffer `np.zeros((500, 6))`** ব্যবহার করবো। মেমোরি একবারই অ্যালোকেট (Allocate) হবে। ক্যান্ডেল আপডেট শুধু Array Index-এ হবে। এতে RAM Management ১০০% ফিক্সড থাকবে এবং CPU Cache Locality-র কারণে স্পিড হবে মাইক্রোসেকেন্ড লেভেলের।

### ৩. Proper Data Structure: TimescaleDB Hypertable & Decimal
- **Problem:** নরমাল SQL টেবিল টাইম-সিরিজ ডেটার জন্য বানানো হয়নি। 
- **Solution:** Pydantic `OHLCVCandle` (Decimal & ticks_count) স্কিমার পাশাপাশি SQLModel-এ আমরা explicitly **TimescaleDB Hypertable** কনফিগার করবো (Partitioning by time)। এতে মিলিয়ন মিলিয়ন ক্যান্ডেল স্টোর হলেও কোয়েরি হবে চোখের পলকে।

---

## 🛠️ The Sub-Phased Implementation Blueprint

### Phase 3.1: The Immutable Data Contracts
**[NEW] `backend/schemas/ohlcv.py`**
- Pydantic Model `OHLCVCandle` with `Decimal` for OHLCV and `ticks_count`.
**[MODIFY] `backend/database/models.py`**
- `OHLCVDataDB` টেবিল তৈরি এবং Alembic-এর মাধ্যমে একে **TimescaleDB Hypertable**-এ রূপান্তর করা।

### Phase 3.2: The Apex Aggregator (Zero Allocation)
**[MODIFY] `backend/engines/ta_smc_engine/aggregator.py`**
- `deque` অফ ডিকশনারি মুছে ফেলে, একে **Numpy Ring Buffer**-এ আপডেট করা।

### Phase 3.3: The Resilient Stream Consumer & Hot-Config
**[NEW] `backend/engines/ta_smc_engine/feed_listener.py`**
- **Redis Streams (XREADGROUP):** ইনজেশন লেয়ার থেকে ডেটা রিড করবে (Zero Message Loss)।
- **Hot-Config:** ডায়নামিক টাইমফ্রেম ফেচ করবে।

### Phase 3.4: Backpressured Database Archiver
**[MODIFY] `backend/engines/ta_smc_engine/feed_listener.py`**
- একটি `asyncio.Queue` মেমোরিতে ক্যান্ডেল হোল্ড করবে এবং প্রতি ৩ সেকেন্ডে ডেটাবেসে Bulk Insert করবে। ডেটাবেস সেভ হওয়ার পরই Redis `ohlcv_data:*` এ ব্রডকাস্ট করবে।

---

> [!CAUTION]
> **Strict Adherence to Sub-Phase Protocol**
> Phase 3.1 শেষ না করে 3.2 তে যাওয়া যাবে না। প্রতিটি সাব-ফেজ শেষে আপনার পারমিশন নিয়ে পরবর্তী ধাপে মুভ করবো।

## 🧪 Verification Plan
- **Chaos Testing (Disconnect Simulation):** Aggregator-কে ম্যানুয়ালি কিল (Kill) করে আবার চালু করা হবে। চেক করা হবে Redis Streams থেকে সে মিস হওয়া টিকগুলো রিকভার করতে পারছে কিনা (Zero Data Loss Test)।
- **Memory Profiling:** `memory_profiler` দিয়ে দেখা হবে Ring Buffer ব্যবহারের কারণে RAM ইউসেজ পুরোপুরি ফ্ল্যাট (Flat) আছে কিনা।
