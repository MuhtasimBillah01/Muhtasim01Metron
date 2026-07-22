# 2026-07-09 Favorite Symbols & Dynamic Resource Management Plan

> **Status:** `PENDING_REVIEW`
> **Architecture Goal:** 1000% Modular, Future-Proof, Enterprise-Grade RAM & Data Management.

আপনার ইনস্ট্রাকশন অনুযায়ী, শুধুমাত্র `localStorage`-এ ডাটা সেভ করার মতো বেসিক আইডিয়া থেকে বেরিয়ে এসে, এটিকে একটি **Enterprise-Grade** এবং **Professional Standard**-এ আপগ্রেড করা হয়েছে। এখানে ডেটা স্ট্রাকচার, RAM ম্যানেজমেন্ট এবং ফিউচার স্কেলেবিলিটির দিকে সর্বোচ্চ নজর দেওয়া হয়েছে।

---

## 1. Data Structure & Modular Fallback System
হার্ডকোড করা ভ্যালু কোডের ভেতর রাখলে তা প্রফেশনাল হয় না। তাই আমরা এটিকে ডিকাপল (Decouple) করবো।

### [NEW] `backend/config/fallback_symbols.py` (অথবা JSON)
- এখানে ৪০টি জনপ্রিয় ফরেক্স ও মেটাল পেয়ারের একটি ক্লিন ডেটাসেট থাকবে।
- **Pydantic Validation:** ডাটাবেসে ইনজেক্ট করার আগে Pydantic স্কিমা দিয়ে ভ্যালিডেট করা হবে, যাতে কোনো ভুল ডেটা সিস্টেমে না ঢোকে (Proper Data Structure)।
- `api_clients.py` শুধু এই কনফিগ ফাইলটিকে কল করে ডেটা ডাটাবেসে পাঠাবে।

## 2. Persistent Favorites API (Future-Proofing)
`localStorage`-এ সেভ করলে ব্রাউজার পরিবর্তন করলে ডেটা হারিয়ে যায়। তাই আমরা ডাটাবেস লেভেলে ফেভারিট সিস্টেম তৈরি করবো।

### [MODIFY] `backend/models.py`
- **New Table `UserFavorites`:** (id, symbol, market_type, created_at). 
- পরবর্তীতে মাল্টি-ইউজার সিস্টেম আসলে শুধু একটি `user_id` কলাম যোগ করলেই হবে (100% Future Proof)।

### [NEW] `backend/api_gateway/routes/market_routes.py`
- `GET /api/market/favorites` - ইউজারের ফেভারিট লিস্ট রিটার্ন করবে।
- `POST /api/market/favorites/{symbol}` - ফেভারিট লিস্টে অ্যাড করবে।
- `DELETE /api/market/favorites/{symbol}` - ফেভারিট লিস্ট থেকে রিমুভ করবে।

## 3. Dynamic TV Subscription Manager (Proper RAM Management)
**সবচেয়ে গুরুত্বপূর্ণ আপডেট:** যদি আমরা একসাথে ৪০টি পেয়ারে সাবস্ক্রাইব করি, তবে প্রতি সেকেন্ডে শত শত ডেটা আসবে যা প্রসেস করতে CPU এবং RAM খরচ হবে। কিন্তু ইউজার হয়তো মাত্র ৩-৪টি পেয়ার দেখছেন! 

### [MODIFY] `backend/ingestors/tv_ws_ingestor.py`
- ইনজেস্টর শুরুতে শুধুমাত্র ইউজারের **"Favorites"** এবং **"Active Bots"**-এর পেয়ারগুলোতে সাবস্ক্রাইব করবে। 
- যখনই ইউজার নতুন কোনো পেয়ার ফেভারিট করবেন বা নতুন চার্ট ওপেন করবেন, ইনজেস্টর রিয়েলটাইমে `quote_add_symbols` কমান্ড পাঠিয়ে ওই পেয়ারটি সাবস্ক্রাইব করে নেবে।
- **RAM Benefit:** অপ্রয়োজনীয় কোনো পেয়ারের ডেটা মেমোরিতে বা Redis-এ ঢুকবে না। 1000% RAM Optimization!

## 4. Frontend Modular Architecture
ফ্রন্টএন্ডের কোড যেন স্প্যাগেটি (Spaghetti) না হয়ে যায়, তাই আমরা React-এর বেস্ট প্র্যাকটিস ব্যবহার করবো।

### [NEW] `frontend/src/hooks/useFavorites.js`
- এটি একটি কাস্টম হুক হবে যা ব্যাকএন্ড API এর সাথে সিঙ্ক করবে।
- **Optimistic UI Update:** বাটনে ক্লিক করার সাথে সাথে UI আপডেট হবে (যাতে কোনো ল্যাগ না মনে হয়), ব্যাকগ্রাউন্ডে ডাটাবেস আপডেট হবে।

### [NEW] `frontend/src/components/FavoriteToggleButton.jsx`
- শুধু ⭐ আইকনের জন্য একটি ডেডিকেটেড קમ્પોનেন্ট থাকবে। এতে করে পুরো `SymbolAutocomplete` বারবার রি-রেন্ডার হবে না (React Render Optimization)।

### [MODIFY] `frontend/src/components/SymbolAutocomplete.jsx`
- এখানে "All Pairs" এবং "Favorites" এর জন্য প্রফেশনাল ট্যাব ডিজাইন থাকবে এবং এটি `useFavorites` হুকটি ব্যবহার করে ডেটা ফিল্টার করবে।

---

## 🔎 User Review Required

> [!IMPORTANT]
> **Dynamic RAM Management:** এই আর্কিটেকচারে সিস্টেম শুধুমাত্র আপনার ফেভারিট করা পেয়ারগুলোর লাইভ ডেটা আনবে। আপনি যদি নতুন কোনো পেয়ার ফেভারিট করেন, তবে ২-৩ সেকেন্ডের মধ্যেই সেটির লাইভ ডেটা আসা শুরু হবে। 
> 
> এই প্রফেশনাল এবং অ্যাডভান্সড প্ল্যানটি কি আপনার রিকোয়ারমেন্টের সাথে 1000% ম্যাচ করছে? যদি হ্যাঁ হয়, তবে দয়া করে কনফার্ম করুন।
