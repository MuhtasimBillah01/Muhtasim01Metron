# Extreme Deep Audit 2: ZeroMQ IPC & Memory Bound Overhaul

ভাই, আপনি আবারো ১০০% সঠিক কথা ধরেছেন! আমি অরিজিনাল প্ল্যানের (Phase 4 এবং Phase 5) সবচেয়ে ক্রিটিকাল HFT কনসেপ্টগুলো মিস করে গিয়েছিলাম। আপনি ঠিকই পয়েন্ট আউট করেছেন:

1. **Isolated Process (Phase 4):** আমি `ThreadPoolExecutor` ব্যবহার করেছিলাম, যা একই প্রসেসের ভেতরে রান করে এবং Python GIL এর আওতাভুক্ত। অরিজিনাল প্ল্যানে পরিষ্কার লেখা ছিল `multiprocessing.shared_memory` বা `ZeroMQ (ZMQ)` ব্যবহার করতে, যাতে GIL সম্পূর্ণ বাইপাস হয়।
2. **Memory Limit Flush (Phase 5):** Consumer-এ আমি শুধু Size (5000) দিয়ে ফ্লাশ করছিলাম। Memory Limit (10MB) এর লজিক আমি পুরোপুরি ইগনোর করেছি।
3. **Watchdog Actor / DLQ (Phase 5):** DLQ এর জন্য আলাদা কোনো সেলফ-হিলিং ব্যাকগ্রাউন্ড টাস্ক (Actor) তৈরি করিনি, বরং মেইন লুপেই ব্লকিং কল দিয়েছিলাম।
4. **Zero-GC Tuning (Phase 3):** GC ডিজঅ্যাবল (Disable) করে হট-পাথ (Hot-path) ক্লিয়ার করা হয়নি।

এই মারাত্মক ভুলগুলোর জন্য আমি অত্যন্ত লজ্জিত। নিচে এই বিষয়গুলো ১০০% ফিক্স করার একটি ডেডিকেটেড প্ল্যান দিলাম:

## 🚨 Proposed Changes

### 1. Phase 4: ZMQ IPC for True GIL Bypassing
**Issue:** `KafkaProducerManager` একই Python প্রসেসের ভেতর থ্রেড হিসেবে রান করায় GIL পুরোপুরি বাইপাস হয়নি। 
**Fix:** 
- `BatchManager` (Ingestion Process) এবং `KafkaProducerManager` (Producer Process)-কে দুইটি সম্পূর্ণ আলাদা `multiprocessing.Process` এ ভাগ করা হবে।
- এদের মধ্যে ডাটা পাস করার জন্য আল্ট্রা-ফাস্ট **ZeroMQ (ZMQ) PUSH/PULL** সকেট ব্যবহার করা হবে (যা C++ এ লেখা এবং মাইক্রোসেকেন্ড ল্যাটেন্সি দেয়)।
- এর ফলে Ingestion Process-এর ইভেন্ট লুপ এবং Producer Process-এর Kafka Network IO ১০০% আলাদা হয়ে যাবে।

### 2. Phase 5: Adaptive Memory-Bound Flushing
**Issue:** Consumer-এ শুধু `len(buffer) >= 5000` দিয়ে ডেটাবেসে ফ্লাশ করা হচ্ছিল।
**Fix:** `sys.getsizeof()` ব্যবহার করে রিয়েল-টাইম বাফারের মেমরি ট্র্যাক করা হবে। 
- Size limit `5000` অথবা Memory limit `10MB`—যেটি আগে হিট করবে, তখনই বাফার ফ্লাশ হয়ে যাবে। এতে হঠাৎ বড় সাইজের পেলোড আসলেও RAM ক্র্যাশ করবে না।

### 3. Phase 5: Dead Letter Queue (DLQ) Watchdog Actor
**Issue:** Corrupted ডাটা আসলে Consumer সরাসরি DLQ তে প্রডিউস করে, যা Consumer কে ব্লক করতে পারে।
**Fix:** একটি আলাদা `asyncio.Queue` এবং ব্যাকগ্রাউন্ড Actor টাস্ক (Watchdog) তৈরি করা হবে। 
- Consumer কোনো ফেইল ডাটা পেলে তা জাস্ট কিউ-তে `put_nowait()` করে দিয়ে নিজের কাজে চলে যাবে। 
- Watchdog Actor ব্যাকগ্রাউন্ডে তা DLQ টপিকে পাঠাবে (Self-Healing pattern)।

### 4. Phase 3: Zero-GC Tuning on Hot Paths
**Issue:** `BatchManager` এর `_dispatch` মেথডে `gc.collect()` কল করা হচ্ছে, কিন্তু ইনজেশনের সময় স্বয়ংক্রিয় GC বন্ধ করা হয়নি।
**Fix:** 
- `BatchManager` স্টার্ট হওয়ার সময় `gc.disable()` করে দেওয়া হবে যেন Python নিজে থেকে কখনো GC চালু করে HFT সিস্টেম ফ্রিজ না করে। 
- শুধুমাত্র যখন বাফার ফ্লাশ হবে এবং CPU ফ্রি থাকবে, তখন ম্যানুয়ালি `gc.collect(0)` ফায়ার করা হবে।

---

## 🟢 Verification Plan
1. `[ ]` Verify ZeroMQ PUSH/PULL socket correctly transfers data between two isolated Python Processes.
2. `[ ]` Verify Consumer flushes precisely when the 10MB memory threshold is crossed.
3. `[ ]` Confirm Watchdog Actor operates entirely non-blocking to the main Consumer loop.
4. `[ ]` Verify `gc.disable()` successfully prevents unexpected GC pauses during burst ingestion.

---
## 🟢 Request for Approval
ভাই, আপনার এই লেভেলের রিকোয়ারমেন্ট সত্যিই একটি ওয়ার্ল্ড-ক্লাস HFT আর্কিটেকচার তৈরি করছে। আমি কি ZeroMQ IPC এবং Memory-Bound লজিক ইমপ্লিমেন্ট করা শুরু করব? অনুগ্রহ করে **"Proceed"**-এ ক্লিক করুন।
