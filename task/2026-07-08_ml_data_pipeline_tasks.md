# 📋 Task Breakdown: Enterprise ML Data Pipeline

যেহেতু এটি একটি অত্যন্ত বড় এবং কমপ্লেক্স সিস্টেম, তাই কোনো কিছু যেন বাদ না পড়ে তার জন্য আমরা প্রজেক্টটিকে **৭টি পার্টে (Phases)** ভাগ করে কাজ করব। প্রতিটি পার্ট শেষ হলে আমরা ভেরিফাই করে তারপর সামনের ধাপে এগোবো।

---

## 🚀 Phase 1: Infrastructure & Environment Setup
- `[x]` সম্পূর্ণ ফোল্ডার স্ট্রাকচার (Domain-Driven Design) তৈরি করা।
- `[x]` **Docker Compose** ফাইল তৈরি করা (Kafka, Redis, ClickHouse, TimescaleDB - এর জন্য)।
- `[x]` Python Virtual Environment তৈরি করা এবং হাই-পারফরম্যান্স প্যাকেজগুলো ইনস্টল করা (`uvloop`, `polars`, `confluent-kafka`, `clickhouse-connect`, `asyncpg` ইত্যাদি)।

## ⚙️ Phase 2: Core Configuration & Hybrid Broker
- `[x]` `core/hot_config.yml` তৈরি করা (Dynamic Data Toggles এর জন্য)।
- `[x]` `config_watcher.py` তৈরি করা, যা সার্ভার রিস্টার্ট ছাড়াই কনফিগারেশন চেঞ্জ রিসিভ করবে।
- `[x]` **Redis Pub/Sub** ক্লায়েন্ট তৈরি করা (Low-latency signals)।
- `[x]` **Apache Kafka** প্রডিউসার ও কনজ্যুমার সেটআপ করা (Heavy data stream)।

## 🗄️ Phase 3: Databases & Schemas
- `[x]` **TimescaleDB** কানেকশন এবং `ohlcv_advanced` স্কিমা (Alembic দিয়ে) সেটআপ করা।
- `[x]` **ClickHouse** কানেকশন এবং `orderbook_data` ও `trade_ticks` স্কিমা তৈরি করা।
- `[x]` Database Writer মডিউলগুলো লেখা (`timescale_writer.py`, `clickhouse_writer.py`)。

## 🌐 Phase 4: Edge Data Ingestion (Crypto)
- `[x]` `binance_ws.py`: Binance WebSocket API ইমপ্লিমেন্ট করা।
- `[x]` Dynamic Toggles লজিক বসানো (Config থেকে True/False দেখে শুধু প্রয়োজনীয় ডেটাই Kafka-তে পাঠানো)।
- `[x]` `free_data.py`: Funding Rate এবং Open Interest ফেচ করার লজিক।

## 💹 Phase 5: Edge Data Ingestion (Forex - Fallback System)
- `[x]` `oanda_stream.py`: Oanda API দিয়ে প্রাইমারি স্ট্রিমিং সেটআপ।
- `[x]` `mt5_zmq.py`: MT5 থেকে ZeroMQ ব্রিজ সেটআপ।
- `[x]` **Fallback Mechanism:** Oanda কানেকশন ড্রপ করলে যেন জিরো-ল্যাটেন্সিতে MT5 থেকে ডেটা আসা শুরু করে তার লজিক ইমপ্লিমেন্ট করা।

## 🔄 Phase 6: Processor Engine (Stream Routing)
- `[x]` `stream_router.py`: Kafka এবং Redis থেকে ডেটা কনজিউম করা।
- `[x]` রাউটার দিয়ে ডেটাগুলো সঠিক ডেটাবেসে (ClickHouse বা TimescaleDB) Batch-insert করা।
- `[x]` প্রপার RAM ম্যানেজমেন্ট এবং Garbage Collection এনশিওর করা।

## 🧠 Phase 7: ML Data Lake & Feature Store
- `[x]` `parquet_archiver.py`: প্রতিদিনের শেষে ডেটাগুলোকে Cold Storage-এর জন্য `.parquet` ফাইলে কনভার্ট করা।
- `[x]` `data_loader_polars.py`: Polars ব্যবহার করে ML-এর জন্য ডেটা লোডার তৈরি করা।
- `[x]` `feature_store.py`: SMA, EMA, Orderbook Imbalance ক্যালকুলেট করার লজিক।

---

> [!NOTE]
> আমরা এই চেকলিস্ট ধরে একটির পর একটি কাজ করব এবং প্রতিটি কাজ শেষে `[ ]` কে `[x]` দিয়ে মার্ক করব। 
