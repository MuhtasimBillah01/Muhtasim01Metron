# Task: Enterprise-Grade Market Data Ingestion Engine (TradingView WS)

## 🏗️ Part 1: Data Acquisition (17-Layer Alignment)

### 🔴 Layer 2 Tasks (External API & Connectivity Layer)
- `[x]` **L2.1:** `backend/requirements.txt` আপডেট করা (`orjson`, `websockets` প্যাকেজ যুক্ত করা)।
- `[x]` **L2.2:** `backend/ingestors/core/interfaces.py` তৈরি করা এবং `BaseTransport` (নেটওয়ার্ক) ও `BaseAdapter` (প্রোটোকল) Abstract Base Classes ডিফাইন করা।
- `[x]` **L2.3:** `backend/ingestors/core/ws_transport.py` তৈরি করা। `websockets` লাইব্রেরি ব্যবহার করে Async Connection, Ping/Pong Heartbeat এবং Exponential Backoff Reconnection ইমপ্লিমেন্ট করা।
- `[x]` **L2.4:** `backend/ingestors/providers/tv_adapter.py` তৈরি করে TradingView-এর `~m~[length]~m~[payload]` ফরম্যাটের জন্য string parser/builder ইমপ্লিমেন্ট করা এবং `quote_create_session` ও `quote_add_symbols` (`OANDA:EURUSD`) রিকোয়েস্ট তৈরি করা।
- `[x]` **L2.5:** Protocol Change Detection লজিক অ্যাড করা। সার্ভার রেসপন্স আন-এক্সপেক্টেড হলে টার্মিনালে/লগে `could not connect due to protocall changed. please update your protocall.` প্রিন্ট করা এবং কোডে ইনস্ট্রাকশন কমেন্ট (Comment) করে দেওয়া।

### 🟢 Layer 3 Tasks (Raw Data Ingestion & Normalization Layer)
- `[x]` **L3.1:** `backend/ingestors/core/models.py` তৈরি করা এবং `slots=True` ও `frozen=True` যুক্ত `MarketTick` dataclass তৈরি করা। 
- `[x]` **L3.2:** `backend/processor/tick_normalizer.py` তৈরি করা এবং `orjson` ব্যবহার করে Layer 2 থেকে আসা র (Raw) ডেটাকে Zero-Copy Deserialization করে `MarketTick` মডেলে নরমালাইজ করা।

### 🔵 Layer 4 Tasks (Real-time Streaming & Batching Layer)
- `[x]` **L4.1:** `backend/ingestors/tv_ws_ingestor.py` (মেইন এন্ট্রি ক্লাস) তৈরি করে Layer 2 এবং Layer 3 কে একসাথে যুক্ত (Inject) করা।
- `[x]` **L4.2:** Backpressure Management-এর জন্য `asyncio.Queue(maxsize=5000)` সেটআপ করা এবং Stale Data Drop (Shedding) লজিক ইমপ্লিমেন্ট করা।
- `[x]` **L4.3:** `backend/processor/stream_router.py`-এর সাথে `TVWSIngestor` কানেক্ট করে Redis Pub/Sub বা Stream-এ ডেটা পুশ করা।

---

## 🔎 Verification (Mendetory Task)
- `[x]` **Verification 1:** Terminal বা Logger-এ লাইভ `MarketTick` Batch ডেটা প্রিন্ট করে ভেরিফাই করা।
- `[x]` **Verification 2:** Backend, Database এবং Redis-এর প্যারামিটারগুলো ঠিকমতো আপডেট হচ্ছে কি না এবং আগের লেয়ারগুলোতে কোনো কনফ্লিক্ট হচ্ছে কি না, তা `Mendetory task` রুলস অনুযায়ী চেক করা।
  - **Fixed:** Frontend WS Connection-কে Redis PubSub-এর সাথে যুক্ত করা হয়েছে।
  - **Fixed:** TV Symbol (`EURUSD`) কে Oanda DB Format (`EUR_USD`)-এ ম্যাপ করা হয়েছে।
  - **Fixed:** Database-এ ফ্রি TV Symbols ইন্জেক্ট করা হয়েছে এবং `TVWSIngestor` ডাইনামিকালি DB থেকে সিম্বল লোড করছে।
  - **Fixed:** Queue Processor-এ True Micro-batching (Max 100 ticks per batch) যুক্ত করা হয়েছে।
  - **Fixed:** TV Protocol Custom Heartbeat (`~h~`) Echo করা হয়েছে।
