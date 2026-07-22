# Phase 1 Summary & Phase 2 Implementation Plan

## ✅ Phase 1: Infrastructure & Database Architecture (Completed)

আলহামদুলিল্লাহ, Phase 1 এ আমরা সম্পূর্ণ এন্টারপ্রাইজ-গ্রেড (Enterprise-Grade) ইনফ্রাস্ট্রাকচার সেটআপ করেছি। 

---

## 🚀 Phase 2: Real-time Data Ingestion & Streaming (Advanced Professional Architecture)

Phase 2-এর লক্ষ্য হলো রিয়েল-টাইম মার্কেট ডেটা (Crypto, Oanda, MT5) ফেচ করে হাইব্রিড ব্রোকারে (Kafka + Redis) পাঠানো। আপনার দেওয়া গাইডলাইন অনুযায়ী, সিস্টেমটিকে **1000% মডুলার**, **ফিউচার-প্রুফ**, **প্রপার RAM ম্যানেজমেন্ট** এবং **প্রপার ডেটা স্ট্রাকচার** মেইনটেইন করে ডিজাইন করা হয়েছে, যেন কোনো ইনফরমেশন রিকোয়ারমেন্টস বাদ না পড়ে।

### 📌 Architecture & Design Principles (Confirmed Hybrid Approaches)

#### 1. Proper RAM Management & Processing (1000% Optimized)
*আপনার পয়েন্ট: "Pandas ব্যবহার না করলে ডেটাতে প্রবলেম হতে পারে" - রিয়েল-টাইম স্ট্রিমিংয়ে টিক-বাই-টিক ডেটার জন্য Pandas অনেক স্লো এবং RAM ব্লক করে।*
- **⭐ CONFIRMED HYBRID OPTION:** রিয়েল-টাইম ডেটা রিসিভ এবং ভ্যালিডেট করার জন্য **`asyncio + Pydantic`** ব্যবহার করা হবে (যাতে কোনো ডিলে না হয়)। এবং যখন ডেটাকে এগ্রিগেট (যেমন- টিক ডেটা থেকে ১-মিনিট ক্যান্ডেল তৈরি) করতে হবে, তখন **`Polars`** ব্যবহার করা হবে। এতে ডেটার 100% একুরেসি থাকবে এবং RAM 200MB এর নিচে থাকবে। Garbage Collection (GC) ম্যানুয়ালি অপ্টিমাইজ করা হবে মেমোরি লিক রোধ করতে।

#### 2. Zero-Restart Hot-Config (Dynamic System)
*আপনার প্রশ্ন: "Option 2,Option 3 and hybrid Option: ei 3 ta option mile akti hybrid system korte chai kora jabe?"*
- **⭐ CONFIRMED HYBRID OPTION:** জি, অবশ্যই করা যাবে! আমরা **`Redis Pub/Sub`** কে প্রাইমারি কনফিগ সোর্স হিসেবে ব্যবহার করব। যদি কোনো কারণে Redis ডাউন থাকে, তবে ফলব্যাক (Fallback) হিসেবে লোকাল `config.yml` ফাইল থেকে কনফিগ লোড করবে। 

#### 3. Strict Data Structure, Validation & Database Schemas (MANDATORY RULE)
*প্রতিটি ডেটা পয়েন্ট যেন কোনোভাবেই মিসিং না হয়, তার জন্য কড়া ডেটা স্ট্রাকচার এবং ডেটাবেজ ভ্যালিডেশন রাখা হয়েছে।*
- **⭐ CONFIRMED HYBRID OPTION:** অ্যাপ্লিকেশনের ভেতরে লজিক্যাল ভ্যালিডেশনের জন্য **`Pydantic V2`** ব্যবহার করা হবে। এবং ডেটা যখন Kafka-তে পাঠানো হবে, তখন তা **`Apache Avro`** বা **`Protobuf`** এ সিরিয়ালাইজ করে পাঠানো হবে। 
- **Database & Alembic:** যখনই কোনো ডেটাবেজ ইন্টারঅ্যাকশন হবে (যেমন ইনজেকশন লগস বা কনফিগ স্টোর), তখন **SQLAlchemy 2.0** মডেল এবং **Alembic Migrations** ব্যবহার করে ডেটাবেজ স্কিমা আপডেট করা হবে। 
- **Row/Column Integrity:** ম্যান্ডেটরি রুল অনুযায়ী, ডেটাবেজের প্রতিটি Row এবং Column-এর প্যারামিটার চেক করা হবে, যেন Pydantic মডেল এবং Database টেবিল 100% সিঙ্ক থাকে।

#### 4. Resiliency, Fault Tolerance & Information Completeness
- **⭐ CONFIRMED HYBRID OPTION:** API কানেকশনের জন্য **Circuit Breaker + Exponential Backoff** থাকবে। কোনো ইনফরমেশন যেন হারিয়ে না যায়, সেজন্য কোনো ইনভ্যালিড ডেটা এলে তা ড্রপ না করে **Kafka Dead Letter Queue (DLQ)** তে পাঠানো হবে ইনভেস্টিগেশনের জন্য। Graceful Shutdown এর মাধ্যমে বাফারের ডেটা Redis-এ সেভ করে তারপর অফ হবে।

#### 5. Stream Router & Batch Manager (Why Batching?)
*নেটওয়ার্ক ওভারহেড এবং I/O ব্লকিংয়ের কারণে সিস্টেম ক্র্যাশ এড়াতে ব্যাচিং অপরিহার্য।*
- **⭐ CONFIRMED HYBRID OPTION:** **Time & Size Hybrid Buffer**। অর্থাৎ, ৫০০ রেকর্ড পূর্ণ হলে সাথে সাথে পাঠাবে, অথবা ১০০ মিলিসেকেন্ড পার হয়ে গেলে (রেকর্ড ৫০০ না হলেও) পাঠিয়ে দেবে। এতে লেটেন্সি এবং র‍্যাম দুটোরই ব্যালেন্স থাকবে।

### 🛠️ Proposed Modular Directory Structure (All Engines Included)

```text
backend/
├── core/
│   ├── hot_config.py        # Redis Pub/Sub + YAML Fallback
│   ├── circuit_breaker.py   # Resiliency & Reliability
│   └── logger.py            # Async Structured Logging
├── schemas/                 # Pydantic (Internal) & Avro/Protobuf (Kafka)
├── database/
│   ├── models.py            # SQLAlchemy 2.0 Models (Row/Col tracking)
│   └── alembic/             # Database Schema Migrations
├── ingestion/               # 1000% Modular 
│   ├── base_streamer.py     # Abstract Base Class (ABC)
│   ├── crypto/
│   │   └── binance_ws.py    # Binance Websocket
│   └── forex/
│       ├── oanda_stream.py  # Oanda API (Token via .env + Fallback mechanism)
│       └── mt5_bridge.py    # MT5 Bridge Implementation (Active)
└── processor/
    ├── stream_router.py     # Routes to Redis (Signals) & Kafka (Bulk)
    └── batch_manager.py     # Time/Size Hybrid Batching
```

### ⚠️ User Configuration & Review Required

> [!IMPORTANT]
> **.env File Update & Oanda Fallback:** 
> Oanda এর জন্য বাংলাদেশ থেকে অ্যাকাউন্ট করার রেস্ট্রিকশন থাকায় আমরা Oanda-এর পুরো কোড স্ট্রাকচার রেডি করে রাখব। তবে একটি **Fallback Mechanism** রাখব, যাতে Oanda এর API Token না থাকলেও সিস্টেম ক্র্যাশ না করে। যখন আপনি অ্যাকাউন্ট পাবেন, তখন `.env` ফাইলে শুধু টোকেন বসালেই Oanda রিয়েল-টাইম ডেটা দেওয়া শুরু করবে ইনশাআল্লাহ।
> 
> `OANDA_API_TOKEN=your_token_here_or_leave_empty`
> `OANDA_ACCOUNT_ID=your_account_id`
> `MT5_LOGIN=...`

> [!CAUTION]
> **MANDATORY SYSTEM CHECK:** 
> প্রতিবার আপডেটের সময় এবং কোড রান করার আগে নিচের জিনিসগুলো ম্যান্ডেটরিভাবে চেক করা হবে:
> 1. **Frontend:** API / Websocket কানেকশন ঠিকমতো রেসপন্স পাচ্ছে কি না।
> 2. **Backend:** লজিক, র‍্যাম ম্যানেজমেন্ট এবং ব্যাচ প্রসেসিং ঠিকমতো কাজ করছে কি না।
> 3. **Database & Schemas:** Pydantic এবং SQLAlchemy মডেল একুরেট কি না।
> 4. **Alembic:** মাইগ্রেশন লেটেস্ট কি না।
> 5. **Parameters:** ডেটাবেজের প্রতিটি row এবং column-এর ডেটা ঠিকমতো আপডেট এবং ইনসার্ট হচ্ছে কি না। 
> কোনো ইনফরমেশন রিকোয়ারমেন্টস যেন বাদ না পড়ে, তার জন্য অটোমেটেড ভ্যালিডেশন লগ রাখা হবে।

## 📝 Verification Plan
- **NO MOCK DATA (Except Oanda Fallback):** Oanda বাদে (যেহেতু অ্যাকাউন্ট নেই) অন্যগুলোর জন্য কোনো মক ডেটা ব্যবহার করা হবে না। সরাসরি Binance Testnet বা Real API দিয়ে ডেটা ফ্লো এবং RAM usage টেস্ট করা হবে।
- **System Integrity:** Backend, Database row/column এবং Pydantic Schemas-এর এলাইনমেন্ট কনফার্ম করা হবে।
- **End-to-End Alignment:** Frontend-এর জন্য ডেটা রেডি আছে কি না এবং Database-এ ডেটা সঠিকভাবে ম্যাপ হয়েছে কি না তা ভেরিফাই করা হবে।� শাটডাউন করার সময় **Graceful Shutdown** এর মাধ্যমে বাফারের ডেটা Redis-এ সেভ করে তারপর অফ হবে। ans ⭐ HYBRID OPTION (Recommended): INN SHA ALLAH korbo.

#### 5. Stream Router & Batch Manager (Why Batching?)
*আপনার প্রশ্ন: "ব্যাচিং আমরা কেন করব কারণ জানাও।"*
**কারণ:** যদি প্রতি সেকেন্ডে ১০,০০০ টিক ডেটা আসে, আর আমরা যদি প্রতিটা টিকের জন্য আলাদা আলাদা নেটওয়ার্ক রিকোয়েস্ট করে Kafka-তে পাঠাই, তবে নেটওয়ার্ক ওভারহেড এবং I/O ব্লকিংয়ের কারণে সিস্টেম ক্র্যাশ করবে। ব্যাচিং করলে আমরা ৫০০ টিক ডেটা একটি মাত্র প্যাকেটে করে পাঠাতে পারি, যা থ্রুপুট ১০০ গুণ বাড়িয়ে দেয় এবং RAM ও CPU বাঁচায়।
- **Option 1:** Time-based Batching (প্রতি ১০০ মিলিসেকেন্ড পর পর পাঠাবে)।
- **Option 2:** Size-based Batching (প্রতি ৫০০ রেকর্ড হলে পাঠাবে)।
- **Option 3:** Apache Flink (এক্সটারনাল ইঞ্জিন)।
- **⭐ HYBRID OPTION (Recommended):** **Time & Size Hybrid Buffer**। অর্থাৎ, ৫০০ রেকর্ড পূর্ণ হলে সাথে সাথে পাঠাবে, অথবা ১০০ মিলিসেকেন্ড পার হয়ে গেলে (রেকর্ড ৫০০ না হলেও) পাঠিয়ে দেবে। এতে লেটেন্সি এবং র‍্যাম দুটোরই ব্যালেন্স থাকবে। ans ⭐ HYBRID OPTION (Recommended): INN SHA ALLAH korbo.

### 🛠️ Proposed Modular Directory Structure (All Engines Included)

```text
backend/
├── core/
│   ├── hot_config.py        # Redis Pub/Sub + YAML Fallback
│   ├── circuit_breaker.py   # Resiliency
│   └── logger.py            # Async Structured Logging
├── schemas/                 # Pydantic (Internal) & Avro/Protobuf (Kafka)
├── ingestion/               # 1000% Modular 
│   ├── base_streamer.py     # Abstract Base Class (ABC)
│   ├── crypto/
│   │   └── binance_ws.py    # Binance Websocket
│   └── forex/
│       ├── oanda_stream.py  # Oanda API (Token via .env)
│       └── mt5_bridge.py    # MT5 Bridge Implementation (Active)
└── processor/
    ├── stream_router.py     # Routes to Redis (Signals) & Kafka (Bulk)
    └── batch_manager.py     # Time/Size Hybrid Batching
```

### ⚠️ User Configuration & Review Required

> [!IMPORTANT]
> **.env File Update:** 
> Oanda (bangladesh er jonno account korte dicche na ki korbo? oanda er jonno kaj kore rakho account hole api use korbo INN SHA ALLAH fall back macanijom kore rakho) এবং MT5 এর জন্য আমরা `backend/.env` ফাইলে নিচের প্যারামিটারগুলোর স্ট্রাকচার তৈরি করে রাখব। আপনি আপনার সুবিধামতো API টোকেন বসিয়ে দেবেন:
> `OANDA_API_TOKEN=your_token_here`
> `OANDA_ACCOUNT_ID=your_account_id`
> `MT5_LOGIN=...`

> [!NOTE]
> **Mendetory Check:** প্রতিবার আপডেটের সময় frontend (future), backend, database schemas, alembic migrations, এবং database row/columns ঠিকমতো কাজ করছে কি না তা নিশ্চিত করা হবে। ok must do it

## 📝 Verification Plan
- **NO MOCK DATA:** কোনো হার্ডকোডেড বা মক ডেটা ব্যবহার করা হবে না। সরাসরি Binance/Oanda Testnet বা Real API দিয়ে ডেটা ফ্লো এবং RAM usage টেস্ট করা হবে। ok
- **Manual Verification:** কনসোল এবং Kafka/Redis-এ ডেটা স্ট্রিম হচ্ছে কি না তা চেক করা। ok
- **System Integrity:** Backend, Database row/column এবং Pydantic Schemas-এর এলাইনমেন্ট কনফার্ম করা। ok 