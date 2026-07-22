# 2026-07-10 OANDA Historical Downloader Plan (Machine Learning Pipeline)

> **Status:** `PENDING_REVIEW`
> **Architecture Goal:** 1000% Modular, Enterprise-Grade ML Data Pipeline, Zero-Copy Memory Management.

আপনার দেওয়া Account ID (`101-003-39764027-001`) আমি `.env` ফাইলে সফলভাবে সেট করে দিয়েছি। 

এখন, আপনার মেশিন লার্নিং (ML) মডেলগুলোর জন্য "OANDA Historical Downloader" তৈরি করার আর্কিটেকচারাল প্ল্যান নিচে দেওয়া হলো। যেহেতু ML-এর জন্য ৫-১০ বছরের ডেটা (কয়েক মিলিয়ন ক্যান্ডেল) লাগে, তাই সাধারণ স্ক্রিপ্ট দিয়ে এটি করলে RAM ক্র্যাশ করবে। আমরা এটিকে 17-Layer আর্কিটেকচারের স্ট্যান্ডার্ডে বিল্ড করবো।

---

## 1. Data Pipeline Architecture (ML Engine)
আমরা লাইভ ইনজেস্টর এবং হিস্টোরিকাল ইনজেস্টরকে সম্পূর্ণ আলাদা রাখবো। হিস্টোরিকাল ডাউনলোডার শুধুমাত্র অফলাইনে ডেটা প্রিপেয়ার করার কাজ করবে।

### [NEW] `backend/ml_engine/data_pipeline/oanda_downloader.py`
- এটি একটি ডেডিকেটেড মডিউল হবে যা OANDA-এর `REST API` ব্যবহার করে ডেটা আনবে।
- **Pagination Logic:** OANDA একবারে সর্বোচ্চ ৫০০০ ক্যান্ডেল দেয়। আমরা এমন একটি লুপ (Loop) তৈরি করবো, যা অটোমেটিক্যালি টাইম চ্যাঙ্ক (Time Chunk) করে গত ১০ বছরের ডেটা টুকরো টুকরো করে ডাউনলোড করবে।
- **Proxy/VPN Support:** যদি বাংলাদেশ থেকে API ব্লক হওয়ার ভয় থাকে, তবে এর ভেতর `requests.Session()`-এ প্রক্সি কনফিগার করার অপশন থাকবে।

## 2. Zero-Copy Storage & RAM Management
বিপুল পরিমাণ হিস্টোরিকাল ডেটা `CSV` বা ডাটাবেসে (Postgres) রাখাটা ML-এর জন্য খুব স্লো এবং RAM-খেকো।

### The Solution: Parquet Format
আমরা ডেটাগুলোকে সরাসরি **Apache Parquet (`.parquet`)** ফাইলে সেভ করবো।
- **কেন?** Parquet হলো একটি কলামনার স্টোরেজ (Columnar Storage)। এটি ডেটাকে অনেক বেশি কম্প্রেস করে রাখে এবং পাইথনের `Numpy/Pandas`-এ লোড হতে মাত্র কয়েক মিলি-সেকেন্ড সময় নেয়। 
- **Zero-Copy:** Parquet ফাইল থেকে ডেটা সরাসরি Numpy Array-তে লোড হয় (1000% Memory Efficient), যা আপনার ইনস্ট্রাকশনের সাথে পুরোপুরি মিলে যায়।
- **Location:** ডেটাগুলো `backend/ml_engine/data/historical/` ফোল্ডারে সেভ হবে (যেমন: `EUR_USD_H1_2015_2025.parquet`)।

## 3. Data Schema 
মডেল ট্রেইন করার সময় ডেটা যেন একদম নিখুঁত থাকে, তার জন্য নিচের স্ট্রাকচারে কলামগুলো সেভ হবে:
- `timestamp` (Unix MS)
- `open` (Float32)
- `high` (Float32)
- `low` (Float32)
- `close` (Float32)
- `volume` (Int32)

---

## 🔎 User Review Required

> [!IMPORTANT]
> **Dependencies:** এই ডেটাগুলোকে Parquet ফরম্যাটে কনভার্ট করার জন্য আমাদের ব্যাকএন্ডে `pandas` এবং `pyarrow` বা `fastparquet` প্যাকেজ ইনস্টল করতে হবে।
> 
> **Execution:** এই ডাউনলোডারটি লাইভ সার্ভারের (FastAPI/Docker) সাথে অটোমেটিক রান করবে না। যখন আপনার মডেল ট্রেইন করার জন্য ডেটা লাগবে, তখন আপনি কমান্ড লাইন থেকে (যেমন: `python oanda_downloader.py EUR_USD H1`) রান করে ডেটা নামিয়ে নেবেন। 
> 
> এই আর্কিটেকচারটি কি আপনার Machine Learning মডেলের প্ল্যানের সাথে 1000% পারফেক্ট মনে হচ্ছে? যদি হ্যাঁ হয়, তবে ദয়া করে কনফার্ম করুন, আমি ইমপ্লিমেন্টেশন শুরু করবো।
