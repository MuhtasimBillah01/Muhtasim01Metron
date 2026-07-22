# Ultimate HFT Architecture - Phase-by-Phase Implementation Plan

যেহেতু এই আর্কিটেকচারটি অনেক বড় এবং সেনসিটিভ, তাই আমরা এটিকে ৬টি লজিক্যাল ফেজে (Phases) ভাগ করে ইমপ্লিমেন্ট করবো। প্রতিটি ফেজ শেষ হওয়ার পর আমরা ভেরিফাই করবো যে সিস্টেম ঠিকমতো কাজ করছে কিনা। 

---

## 🟢 Phase 1: Core Modularity & IoC (Dependency Injection)
প্রথম ধাপে আমরা সিস্টেমের ভিত্তি (Foundation) শক্ত করবো, যেন কোনো কোড হার্ডকোডেড না থাকে।

1. **Interfaces তৈরি:** `IMessageBroker`, `IDatabaseWriter`, এবং `IIngestionEngine` নামে অ্যাবস্ট্রাক্ট বেস ক্লাস (ABC) তৈরি করা হবে। 
2. **IoC Container:** `core/container.py` নামে একটি ফাইল তৈরি করে সেখানে `Dependency-Injector` বা কাস্টম Factory Pattern সেটআপ করা হবে।
3. **Refactoring:** `StreamRouter` এবং `BatchManager` এর ভেতর থেকে হার্ডকোডেড অবজেক্ট বাদ দিয়ে ইনজেকশন প্যাটার্ন যুক্ত করা হবে।

## 🟢 Phase 2: Serialization & Data Structure Upgrade
এই ধাপে আমরা JSON বাদ দিয়ে বাইনারি (Binary) ডাটা ফরম্যাটে শিফট করবো।

1. **Zero-Copy Serialization:** `msgpack` বা `Apache Arrow` (PyArrow) ইমপ্লিমেন্ট করা হবে, যা ডাটাকে সরাসরি বাইনারিতে কনভার্ট করবে।
2. **Strict Schema Parity:** Pydantic মডেলগুলোকে (`MarketTick`) বাইনারি স্ট্রাকচারের সাথে ম্যাপ করা হবে। 
3. **Producer Update:** Kafka Producer কে বাইনারি ডাটা (bytes) সেন্ড করার জন্য কনফিগার করা হবে। 

## 🟢 Phase 3: RAM Management & Ring Buffers (Zero Allocation)
মেমরি লিক বা GC Stuttering চিরতরে বন্ধ করার জন্য এই ধাপটি সবচেয়ে গুরুত্বপূর্ণ।

1. **Ring Buffer Implementation:** `BatchManager` এ ডায়নামিক লিস্ট (`[]`) এর বদলে একটি ফিক্সড সাইজের `RingBuffer` তৈরি করা হবে (যেমন: `[None] * 100000`)।
2. **In-place Updates:** নতুন টিক আসলে নতুন মেমরি এলোকেট না করে সরাসরি রিং বাফারের ইনডেক্সে ডাটা ওভাররাইট করা হবে।
3. **Zero-GC Tuning:** পাইথনের গার্বেজ কালেক্টর (GC) যেন হট-পাথে (Hot-path) ইন্টারফেয়ার না করে তার ব্যবস্থা করা হবে।

## 🟢 Phase 4: GIL Bypassing & IPC (Layer 4 Producer)
FastAPI এর মেইন ইভেন্ট লুপকে সম্পূর্ণ মুক্ত রাখার জন্য প্রোডিউসারকে আলাদা করা হবে।

1. **Isolated Process:** Kafka Producer কে সম্পূর্ণ আলাদা একটি `Process` এ রান করানো হবে (শুধু থ্রেড নয়)।
2. **Shared Memory / ZMQ:** Ingestion ইঞ্জিন থেকে Producer প্রসেসে ডাটা পাঠানোর জন্য `multiprocessing.shared_memory` বা `ZeroMQ (ZMQ)` ব্যবহার করা হবে, যাতে GIL (Global Interpreter Lock) সম্পূর্ণ বাইপাস হয়।
3. **Idempotency Setup:** Kafka কনফিগারেশনে `enable.idempotence=True` নিশ্চিত করা হবে।

## 🟢 Phase 5: Self-Healing Consumer & Two-Phase Commit (Layer 5 & 6)
Consumer ইঞ্জিনকে ফেইল-সেফ এবং রোবাস্ট করা হবে।

1. **Adaptive Micro-Batching:** `processor_engine/stream_router.py` তে Size (5000) এবং Memory Limit (10MB) উভয়ের ভিত্তিতে বাফার ফ্লাশ লজিক লেখা হবে।
2. **Two-Phase Commit:** TimescaleDB/ClickHouse এ ডাটা ইনসার্ট ১০০% সাকসেসফুল হলে তবেই Kafka-তে অফসেট কমিট (Commit) করার লজিক দেওয়া হবে। 
3. **Watchdog Actor (DLQ):** করাপ্টেড ডাটার জন্য একটি সেলফ-হিলিং ব্যাকগ্রাউন্ড টাস্ক তৈরি করা হবে, যা ডাটাগুলোকে DLQ টেবিলে সরিয়ে নেবে।

## 🟢 Phase 6: Deterministic Lifecycle Machine (FSM)
সিস্টেম স্টার্ট এবং স্টপের জন্য একটি প্রপার স্টেট মেশিন তৈরি করা হবে।

1. **Event-Driven State Machine:** `core/lifecycle.py` তৈরি করা হবে।
2. **Startup Sequence:** `DB_READY` ➔ `KAFKA_READY` ➔ `CONSUMER_READY` ➔ `PRODUCER_READY` ➔ `INGESTION_START` সিকোয়েন্স ডিফাইন করা হবে।
3. **FastAPI Lifespan Integration:** `main.py` এর `lifespan` ব্লককে এই State Machine এর সাথে যুক্ত করা হবে।

---

### ভেরিফিকেশন (Verification Steps per phase)
- **Phase 1-3:** RAM Usage মনিটর করা হবে (যেকোনো লোডে ১০০-১৫০ MB এর নিচে থাকতে হবে)।
- **Phase 4-5:** ডাটা ফ্লো চেক করা হবে (TimescaleDB তে ডাটা ঢুকছে কিনা)।
- **Phase 6:** `docker compose restart backend` দিয়ে দেখা হবে কোনো ডাটা লস হয় কিনা।
