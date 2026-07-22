# 🚀 Enterprise HFT & Institutional ML Data Pipeline (Ultimate Advanced Plan)

## 📌 ১. Project Overview
এই প্ল্যানটি ডিজাইন করা হয়েছে একটি **Institutional Quant / HFT (High-Frequency Trading) ফার্মের আর্কিটেকচার** ফলো করে। SQLite থেকে শিফট করে আমরা এখন সম্পূর্ণ Enterprise-গ্রেড সিস্টেমে যাচ্ছি। Binance এবং Oanda/MT5 থেকে বিলিয়ন বিলিয়ন ডেটা-পয়েন্ট ক্যাপচার করে জিরো-ডেটা-লস (Zero Data Loss) এবং আল্ট্রা-লো ল্যাটেন্সিতে (Ultra-low latency) স্টোর করা এবং Machine Learning-এর জন্য অপটিমাইজ করা হবে।

---

## 🏗️ ২. System Architecture (Hybrid & 1000% Future-Proof)

সাধারণ Microservice এর বদলে আমরা **Event-Driven Architecture (EDA)** ব্যবহার করব। 

### লেয়ার ১: Edge Data Ingestion (Ultra-Low Latency & Modular)
- **Crypto (Binance):** Async Python (`websockets` + `uvloop` for C-level performance) ব্যবহার করে কানেক্ট হবে। 
- **Forex (Oanda & MT5 Hybrid with Fallback):** Oanda (Primary Streaming) এবং MT5 (ZMQ Bridge) দুটি সমান্তরালভাবে চলবে। যদি কোনো কারণে Oanda কানেকশন ড্রপ করে, তবে জিরো-ল্যাটেন্সিতে (Zero-latency) স্বয়ংক্রিয়ভাবে MT5-এ ফলব্যাক (Fallback) করবে, যেন একটি ডেটাও মিস না হয়।
- **Dynamic Data Toggles (Hot-Reload Config System):** কোডের ভেতরে সুইচ না রেখে আমরা একটি **Dynamic YAML Configuration** বা **Admin API** সিস্টেম রাখব। এর সুবিধা হলো, সার্ভার রিস্টার্ট না করেই (Without Restarting), আপনি `config.yaml` পরিবর্তন করে রিয়েল-টাইমে OHLCV, Orderbook বা Tick ডেটা ফেচিং চালু বা বন্ধ করতে পারবেন। এটি সবচেয়ে ইউজার ফ্রেন্ডলি এবং প্রফেশনাল অ্যাপ্রোচ।

### লেয়ার ২: Hybrid Message Broker (Redis + Kafka) - 💥 The Best of Both Worlds
- **Redis (Low-Latency Pub/Sub):** রিয়েল-টাইম ট্রেডিং সিগন্যাল, ড্যাশবোর্ড আপডেট এবং ইনস্ট্যান্ট ওয়ার্কার কমিউনিকেশনের জন্য। এটি মাইক্রোসেকেন্ডে কাজ করবে।
- **Apache Kafka (Heavy-Duty Data Stream):** মার্কেট থেকে আসা বিলিয়ন বিলিয়ন ডেটা প্রথমে Kafka-তে ঢুকবে। যদি ডেটাবেস ক্র্যাশও করে, Kafka ডেটাগুলো মেমোরিতে নিরাপদে রাখবে। জিরো ডেটা লস গ্যারান্টিড। 

### লেয়ার ৩: Ultimate Hybrid Storage (TimescaleDB + ClickHouse + Parquet)
ML এবং HFT-এর জন্য আমরা ইন্ডাস্ট্রির সবচেয়ে পাওয়ারফুল স্টোরেজ ট্রায়ো (Trio) ব্যবহার করব:
1. **TimescaleDB (Relational Hot Storage):** কনফিগারেশন, ইউজার ব্যালেন্স, ট্রেড হিস্ট্রি এবং OHLCV (Aggregated Data) স্টোর করার জন্য। এটি PostgreSQL এর সব সুবিধা দেবে।
2. **ClickHouse (Ultra-Fast OLAP):** Tick Data এবং Orderbook (L2) এর মতো বিলিয়ন বিলিয়ন র' ডেটা (Raw Data) রাখার জন্য। ClickHouse-এ কোয়েরি স্পিড TimescaleDB এর চেয়েও কয়েকশো গুণ ফাস্ট। 
3. **Parquet / Delta Lake (Cold Storage for ML):** মডেল ট্রেইনিংয়ের জন্য ডেটা `.parquet` ফাইলে আর্কাইভে চলে যাবে। 

### লেয়ার ৪: ML Feature Store (Zero Lookahead Bias)
- ডেটা থেকে সরাসরি মডেল ট্রেইন না করে, আমরা একটি **Feature Store** (যেমন- SMA, EMA, Orderbook imbalance আগে থেকে ক্যালকুলেট করে রাখা) বানাব। 

---

## 🗂️ ৩. Proper Data Structure & Schemas (No Missing Info)

সব ধরনের মার্কেট ডাইনামিক্স বোঝার জন্য আমরা মাল্টিপল স্কিমা রাখব, যা আপনার প্রয়োজন অনুযায়ী অন/অফ করা যাবে।

### Schema 1: Market Depth / Orderbook (L2 Data) -> Stored in ClickHouse
```sql
CREATE TABLE orderbook_data (
    timestamp DateTime64(3) CODEC(DoubleDelta, LZ4),
    symbol String,
    best_bid_price Float64,
    best_bid_qty Float64,
    best_ask_price Float64,
    best_ask_qty Float64,
    orderbook_imbalance Float32
) ENGINE = MergeTree()
ORDER BY (symbol, timestamp);
```

### Schema 2: Tick / Trade Data (Aggressive Actions) -> Stored in ClickHouse
```sql
CREATE TABLE trade_ticks (
    timestamp DateTime64(3),
    symbol String,
    price Float64,
    qty Float64,
    is_buyer_maker UInt8, -- True = Aggressive Sell
    liquidation_flag UInt8
) ENGINE = MergeTree()
ORDER BY (symbol, timestamp);
```

### Schema 3: OHLCV + Advanced Features -> Stored in TimescaleDB
```sql
CREATE TABLE ohlcv_advanced (
    timestamp TIMESTAMPTZ NOT NULL,
    symbol VARCHAR(20) NOT NULL,
    timeframe VARCHAR(10) NOT NULL,
    open NUMERIC(18, 8),
    high NUMERIC(18, 8),
    low NUMERIC(18, 8),
    close NUMERIC(18, 8),
    volume NUMERIC(24, 8),
    taker_buy_volume NUMERIC(24, 8),
    funding_rate NUMERIC(10, 8), -- Extra Free Data
    open_interest NUMERIC(24, 8) -- Extra Free Data
);
SELECT create_hypertable('ohlcv_advanced', 'timestamp');
```

---

## 📁 ৪. 1000% Modular Folder Structure (Domain-Driven Design)

```text
backend/
│
├── docker/                 # VPS Deployment Files
│   ├── docker-compose.yml  # One-click start for Kafka, Redis, DBs
│   ├── Dockerfile.worker   # For Python Data Ingestion
│   └── Dockerfile.ml       # For ML Engine
│
├── core/                   # Global Config, UVLoop setup, Logging
│   └── hot_config.yml      # Dynamic toggles (Reloadable)
│
├── infra/                  # Infrastructure Connectors
│   ├── hybrid_broker/      # Kafka & Redis Clients
│   ├── databases/          # TimescaleDB & ClickHouse Connections
│   └── data_lake/          # Parquet file archiver
│
├── ingestion_engine/       # Layer 1: Multi-processed Data Pullers
│   ├── config_watcher.py   # Reloads hot_config.yml changes in real-time
│   ├── crypto/
│   │   ├── binance_ws.py   
│   │   └── free_data.py    
│   └── forex/
│       ├── oanda_stream.py # Primary Source
│       └── mt5_zmq.py      # Fallback Source
│
├── processor_engine/       # Layer 2 & 3: Broker to Hybrid DBs
│   ├── stream_router.py    
│   ├── timescale_writer.py 
│   └── clickhouse_writer.py
│
├── schemas/                # Pydantic validation models
│
└── ml_engine/              # Layer 4: Machine Learning Engine
    ├── feature_store.py    
    ├── data_loader_polars.py # Fast processing (Option 1)
    ├── data_loader_pandas.py # Legacy support (Option 2)
    └── data_loader_dask.py   # Big data distributed processing (Option 3)
```

---

## ⚙️ ৫. Infrastructure, Deployment & Performance Tuning (Zero Bottleneck)

- **Containerization (Docker VPS Ready):** সম্পূর্ণ প্রজেক্টটি **Docker** দিয়ে কন্টেইনারাইজ করা হবে। VPS বা ক্লাউড (AWS/GCP) সার্ভারে যেন এক ক্লিকে ডিপ্লয় করা যায় তার জন্য `docker-compose.yml` থাকবে। প্রতিটি সার্ভিস (Kafka, Redis, ClickHouse, TimescaleDB, Python Workers) আলাদা আলাদা ডকার কন্টেইনারে চলবে, ফলে একটি ক্র্যাশ করলে অন্যটিতে প্রভাব পড়বে না।
- **Zero RAM Leaks:** Python Generator এবং Batch Processing ব্যবহার করা হবে। মেমোরি ক্লিয়ার করার জন্য গারবেজ কালেকশন (Garbage Collection) ম্যানুয়ালি এবং পারফেক্টলি হ্যান্ডেল করা হবে।
- **Hybrid Data Processing (Polars + Pandas + Dask):** ML Data প্রসেসিংয়ের জন্য আমরা কোনো একটি লাইব্রেরির ওপর নির্ভরশীল থাকব আধুনিক হাইব্রিড ইঞ্জিন তৈরি করা হবে:
  - **Option 1 (Polars):** বিলিয়ন রো (Row) ডেটা কয়েক সেকেন্ডে লোড করার জন্য।
  - **Option 2 (Pandas):** ট্র্যাডিশনাল এনালাইসিস এবং এক্সিস্টিং লাইব্রেরি সাপোর্টের জন্য।
  - **Option 3 (Dask / PySpark):** ভবিষ্যতে যদি ডেটা টেরাবাইট (TB) বা পেটাবাইট (PB) ছাড়িয়ে যায়, তখন মাল্টিপল সার্ভারে ডিস্ট্রিবিউটেড প্রসেসিং করার জন্য।
- **Graceful Shutdown:** সিস্টেম বন্ধ করার সময় Kafka ও Redis-এ থাকা কোনো ডেটা হারাবে না, সব প্রসেস করে তারপর অফ হবে।
