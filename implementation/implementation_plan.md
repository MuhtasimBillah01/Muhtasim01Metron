# Bot Configuration - Database & API Integration

এখন পর্যন্ত আমরা ফ্রন্টএন্ডে "Trading Strategy Builder"-এর চমৎকার UI তৈরি করেছি, কিন্তু এই কনফিগারেশনগুলো সেভ করার জন্য কোনো ডেটাবেস কানেকশন বা API তৈরি করা হয়নি। 

আপনার নিয়ম (Rule #3) অনুযায়ী: *"every time check kore dekhba frontend, backend, databese, schemas, alembic... thik moto kaj korche ki na?"*
তাই এখন আমাদের প্রধান কাজ হলো ফ্রন্টএন্ডের এই ডেটাগুলোকে প্রপার ডেটা স্ট্রাকচার মেইনটেইন করে ব্যাকএন্ড ডেটাবেসে (SQLite/PostgreSQL) সেভ করা।

---

## 🏗️ Proposed Changes

### Backend Database (Models & Schemas)
বর্তমানে `BotConfig` টেবিলে শুধু বেসিক কিছু ফিল্ড আছে। এটিকে 1000% ফিউচার-প্রুফ করতে আমরা **JSON Columns** ব্যবহার করব, যাতে ভবিষ্যতে যেকোনো নতুন স্ট্র্যাটেজি বা ইন্ডিকেটর খুব সহজেই যোগ করা যায়।

#### [MODIFY] `models.py`
`BotConfig` মডেলে নিচের নতুন ফিল্ডগুলো যোগ করা হবে:
- `exchange` (String)
- `trading_mode` (String: spot/futures/standard)
- `trading_environment` (String: paper/real)
- `strategy_config` (JSON) - Leverage, Margin Mode সেভ রাখার জন্য।
- `risk_config` (JSON) - Risk %, Take Profit, Stop Loss সেভ রাখার জন্য।
- `indicator_config` (JSON) - EMA, Bollinger, SMC-এর ভ্যালুগুলো সেভ রাখার জন্য।

#### [MODIFY] `schemas.py`
Pydantic স্কিমাতে `BotConfigCreate` এবং `BotConfigResponse` তৈরি করা হবে, যা ফ্রন্টএন্ড থেকে আসা JSON ডেটা ভ্যালিডেট করবে। এটি প্রপার RAM ম্যানেজমেন্ট নিশ্চিত করবে, কারণ ডেটা প্রসেসিংয়ের আগেই ভ্যালিডেশন হয়ে যাবে।

### Backend API
#### [MODIFY] `main.py`
একটি নতুন `POST /api/bots` এন্ডপয়েন্ট তৈরি করা হবে:
- এটি ফ্রন্টএন্ড থেকে পুরো কনফিগারেশন রিসিভ করবে।
- SQLAlchemy এর মাধ্যমে ডেটাবেসে সেভ করবে।

### Frontend Integration
#### [MODIFY] `BotConfig.jsx`
- লেফট প্যানেলের একেবারে নিচে একটি **"Deploy Bot"** (অথবা Save Configuration) বাটন যুক্ত করা হবে।
- বাটনে ক্লিক করলে Axios-এর মাধ্যমে API-তে `POST` রিকোয়েস্ট পাঠানো হবে এবং সাকসেস/এরর মেসেজ (Toast/Alert) দেখানো হবে।

---

## ⚠️ User Review Required

> [!IMPORTANT]
> যেহেতু আমি আপনার মেশিনে টার্মিনাল কমান্ড রান করতে পারছিলগ্ন (উইন্ডোজের একটি পারমিশন এররের কারণে), তাই ডেটাবেস স্কিমা আপডেট করার জন্য আপনাকে আপনার ব্যাকএন্ড টার্মিনালে দুটি ছোট কমান্ড রান করতে হবে।
> 
> **কমান্ড দুটি হলো:**
> 1. `alembic revision --autogenerate -m "add full bot config fields"`
> 2. `alembic upgrade head`
> 
> আমি কোড আপডেট করার পর আপনাকে এই কমান্ডগুলো রান করতে বলব। 

আপনি কি এই প্ল্যানটির সাথে একমত? একমত হলে **"Proceed"** বাটনে ক্লিক করুন, আমি কাজ শুরু করে দেব!
