# Full System Deep Audit & Alignment Plan (1000% Modular Validation)

আপনার নির্দেশিত "1000% Modular, Professional, Future-Proof, Proper RAM Management এবং Proper Data Structure" প্রিন্সিপলগুলোর ওপর ভিত্তি করে পুরো ফ্রন্টএন্ড, ব্যাকএন্ড, ডাটাবেস, স্কিমা, এবং রাউটারগুলোর একটি ডিপ-অডিট (Deep Audit) করার জন্য এই প্ল্যানটি তৈরি করা হয়েছে। 

## 🔍 Audit Scope & Proposed Fixes

### 1. `requirements.txt` & Dependency Sync
- **Observation:** HFT স্পিডের জন্য আমরা `msgpack` এবং ZeroMQ (IPC) ইন্টিগ্রেট করেছি, কিন্তু `backend/requirements.txt` ফাইলে `msgpack` যুক্ত করা হয়নি।
- **Action:** `requirements.txt`-এ `msgpack==1.0.8` এবং অন্যান্য মিসিং লাইব্রেরি আপডেট করা হবে যেন ডেপ্লয়মেন্টের সময় কোনো এরর না আসে।

### 2. Database Schemas, Alembic & Row/Column Validation
- **Observation:** `schemas/models.py`-এ `OHLCVAdvanced` এবং `MarketMetrics` স্কিমা তৈরি করা হয়েছে যেখানে `Numeric(24, 8)` এবং `DateTime(timezone=True)` ব্যবহার করা হয়েছে, যা একদম প্রফেশনাল। তবে, TimescaleDB-তে এগুলোকে **Hypertable** এ কনভার্ট করার কোডটি নিশ্চিত করতে হবে।
- **Action:** `TimescaleDBManager`-এর কানেকশন বুটস্ট্র্যাপের সময় `SELECT create_hypertable('ohlcv_advanced', 'timestamp', if_not_exists => TRUE)` রান করার লজিক ভেরিফাই ও অ্যাড করা হবে। Alembic-এর `env.py` টার্গেট মেটাডেটা ঠিকমতো পাচ্ছে কি না তা চেক করা হবে।

### 3. Writer, Router & Pipeline Audit (ClickHouse & Timescale)
- **Observation:** `ClickHouseWriter` এবং `TimescaleWriter` উভয়েই `insert_batch` ব্যবহার করছে, কিন্তু ডাটা স্ট্রাকচারগুলো পুরোপুরি Tuple/Dictionary হিসেবে যাচ্ছে। 
- **Action:** `StreamRouter` থেকে ডাটা পাস করার সময় Zero-Copy (Numpy / Dictionary) লজিক নিখুঁতভাবে কাজ করছে কি না তা চেক করা হবে। ClickHouse এর LZ4 কম্প্রেশন ঠিকভাবে এনাবল করা আছে কি না দেখা হবে।

### 4. Frontend & React RAM Management
- **Observation:** ফ্রন্টএন্ডে `lightweight-charts` এবং React State (Zustand) ব্যবহার করা হয়েছে। কিন্তু ব্যাকএন্ড থেকে আসা `MarketTick` ডাটা যদি অনেক দ্রুত (HFT) আসে, তবে ফ্রন্টএন্ডের ব্রাউজার মেমরি লিক (Memory Leak) হতে পারে।
- **Action:** ফ্রন্টএন্ডের WebSocket সার্ভিসে ডাটা রিসিভ করার পর তা সাধারণ Array এর বদলে **`Float64Array`** (Typed Arrays) ব্যবহার করে স্টোর করার রেকমেন্ডেশন বা ইমপ্লিমেন্টেশন করা হবে। এতে ব্রাউজারের V8 ইঞ্জিন কোনো গারবেজ কালেকশন স্টাটার (GC Stutter) ছাড়াই চার্ট রেন্ডার করতে পারবে।

---

> [!IMPORTANT]  
> **The 17-Layer Architecture Check:** 
> এই অডিটের মাধ্যমে আমি নিশ্চিত করবো যে Ingestor -> StreamRouter -> ZmqProducer -> ZmqWorker -> KafkaProducer -> KafkaConsumer -> ClickHouse/Timescale pipeline-এর কোথাও কোনো মেমরি লিক, লকিং (Blocking), বা ডাটা স্ট্রাকচার অ্যান্টি-প্যাটার্ন নেই।

## 🟢 User Review Required
ভাই, আপনি কি চান আমি এই ৪টি পয়েন্ট ধরে ধরে কোডগুলো অডিট করে যেখানে যেখানে ফাইন-টিউনিং বা ফিক্স দরকার (যেমন `requirements.txt`, Hypertable Creation, Frontend Typed Arrays) সেগুলো ইমপ্লিমেন্ট করা শুরু করবো?
