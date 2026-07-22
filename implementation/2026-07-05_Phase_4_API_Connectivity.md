# Phase 4: API Connectivity - Implementation Plan (Date: 2026-07-05)

আপনার মতামত অনুযায়ী প্ল্যানটি আপডেট করা হয়েছে। এই ধাপে আমরা ফ্রন্টএন্ড এবং ব্যাকএন্ডের মাঝে ডেটা আদান-প্রদান (Sync) করবো।

## User Feedback Addressed
১. **Master PIN (.env):** PIN আর হার্ডকোড করা থাকবে না, এটি ব্যাকএন্ডের `.env` ফাইল থেকে লোড হবে।
২. **Notifications:** ফ্রন্টএন্ডে Toast Notification (যেমন: `react-hot-toast` বা `react-toastify`) ব্যবহার করা হবে।
৩. **WebSocket Strategy (No Polling):** আমরা Binance-কে বারবার রিকোয়েস্ট (REST API Polling) করবো না। ব্যাকএন্ড সরাসরি Binance-এর লাইভ WebSocket (K-line stream)-এ কানেক্ট হবে। যখনই নতুন ট্রেড হবে, Binance নিজে থেকেই ডেটা পাঠাবে এবং আমাদের ব্যাকএন্ড সেটা রিসিভ করে সাথে সাথে ফ্রন্টএন্ডে পুশ করবে। এতে IP ব্যান হওয়ার কোনো ঝুঁকি থাকবে অ্যাকাউন্টের।
৪. **API Keys State:** Binance API Key এর জন্য আলাদা করে `useState` যুক্ত করার কাজটি আপাতত বাদ রাখা হয়েছে, তবে API কল এবং সাকসেস মেসেজ ইন্টিগ্রেট করা হবে।

---

## Proposed Changes

### 1. Authentication (Master PIN Unlock)
ফ্রন্টএন্ডে একটি লগইন স্ক্রিন যোগ করা হবে। ইউজারের কাছে যদি ভ্যালিড JWT টোকেন না থাকে, তবে তাকে ড্যাশবোর্ড বা অন্য কোথাও যেতে দেওয়া হবে না।

#### [MODIFY] `backend/main.py`
- `.env` ফাইল থেকে `MASTER_PIN` লোড করার ব্যবস্থা।
- লগইন এপিআই (`/api/auth/login`) চেক করবে ইউজারের দেওয়া পিন `.env` ফাইলের পিনের সাথে মেলে কি না।

#### [NEW] `src/pages/Login.jsx`
- একটি সুন্দর গ্লাস-মর্ফিজম UI সহ পিন ইনপুট ফিল্ড।
- লগইন বাটনে ক্লিক করলে ব্যাকএন্ডের `/api/auth/login` এ রিকোয়েস্ট যাবে।
- সফল হলে টোকেনটি `localStorage`-এ সেভ হবে এবং **সাকসেস Toast Notification** দেখানো হবে।

#### [MODIFY] `src/App.jsx`
- Protected Routes (Private Route) লজিক ইমপ্লিমেন্ট করা হবে, যাতে লগইন ছাড়া কেউ অ্যাপের ভেতরে ঢুকতে না পারে।

#### [NEW] `src/api/axios.js`
- Axios এর গ্লোবাল ইনস্ট্যান্স এবং ইন্টারসেপ্টর তৈরি করা হবে, যাতে প্রতিটি API কলের সাথে Header-এ `Authorization: Bearer <token>` অটোমেটিকভাবে যুক্ত হয়।

---

### 2. Dashboard Status Sync
ড্যাশবোর্ডের ব্যালেন্স, প্রফিট ইত্যাদি বর্তমানে হার্ডকোড করা আছে। এগুলো ব্যাকএন্ড থেকে ডায়নামিকভাবে আসবে।

#### [MODIFY] `backend/main.py`
- নতুন একটি GET API (`/api/dashboard/status`) তৈরি করা হবে, যা সাময়িক ফেক ডেটা বা ডেটাবেস থেকে ড্যাশবোর্ডের স্ট্যাটাস (যেমন: Total Balance, Active Bots, Today's Profit, System Health) রিটার্ন করবে।

#### [MODIFY] `src/pages/Dashboard.jsx`
- `useEffect` ব্যবহার করে ব্যাকএন্ড থেকে ডেটা ফেচ করা হবে এবং হার্ডকোডেড ভ্যালুগুলোর জায়গায় ডায়নামিক স্টেট (State) বসানো হবে।

---

### 3. API Credentials Saving
Settings পেজ থেকে API key ব্যাকএন্ডে সেভ করার ব্যবস্থা।

#### [MODIFY] `src/pages/Settings.jsx`
- "Save Keys" বাটনে ক্লিক করলে `axios` দিয়ে ব্যাকএন্ডের `/api/keys` এন্ডপয়েন্টে POST রিকোয়েস্ট পাঠানো হবে।
- সফল হলে ফ্রন্টএন্ডে **Toast Notification** (যেমন: "Keys Saved Successfully") দেখানো হবে।

---

### 4. Live Charting (WebSockets)
Charting পেজে ক্যান্ডেলস্টিকগুলো রিয়েল-টাইমে আপডেট করার সিস্টেম, কোনো ল্যাগ ছাড়া এবং কোনো প্রকার REST API Polling ছাড়া।

#### [NEW] `backend/websocket_manager.py` (অথবা `main.py` তে অ্যাড করা হবে)
- Binance এর `wss://stream.binance.com:9443/ws/btcusdt@kline_1m` এর সাথে সরাসরি WebSocket কানেকশন তৈরি করা হবে। 
- Binance যখনই কোনো নতুন টিক (Tick) বা ক্যান্ডেল আপডেট পাঠাবে, ব্যাকএন্ড সেটা ধরে সাথে সাথে আমাদের ফ্রন্টএন্ডে (Client WebSockets) পাস করে দেবে।
- কানেকশন লাইভ আছে কি না তা চেক করার জন্য Ping/Pong বা Health Check মেকানিজম থাকবে।

#### [MODIFY] `backend/main.py`
- FastAPI তে একটি WebSocket রাউট (`/api/ws/chart/{symbol}`) তৈরি করা হবে, যেখানে ফ্রন্টএন্ড কানেক্ট হবে।

#### [MODIFY] `src/pages/Charting.jsx`
- কম্পোনেন্ট লোড হওয়ার পর `ws://localhost:8000/api/ws/chart/BTCUSDT` তে কানেক্ট হবে।
- নতুন ডেটা রিসিভ হওয়ামাত্রই `candlestickSeries.update(candle)` মেথড ব্যবহার করে চার্ট লাইভ আপডেট করবে।

---

## Verification Plan

### Automated/Manual Verification
- **লগইন টেস্ট:** ভুল পিন দিলে লগইন ফেইল হবে (Toast error)। সঠিক পিন (`1234` বা `.env` এর পিন) দিলে ড্যাশবোর্ডে রিডাইরেক্ট হবে।
- **API সিকিউরিটি:** টোকেন ছাড়া `/api/keys` বা অন্যান্য এন্ডপয়েন্ট কল করলে `401 Unauthorized` আসবে এবং ইউজারকে লগইন পেজে পাঠিয়ে দেবে।
- **WebSocket টেস্ট:** Charting পেজে গেলে ক্যান্ডেলস্টিকগুলো নিজে থেকেই নড়াচড়া করবে (Binance এর লাইভ স্ট্রিমের ডেটা থেকে)। ব্রাউজারের Network Tab থেকে চেক করা হবে যে কোনো REST/HTTP পোলিং হচ্ছে না।
- **সেটিংস টেস্ট:** API Keys ইনপুট দিয়ে সেভ করলে ব্যাকএন্ডের কনসোলে এনক্রিপ্টেড ডেটা সেভ হওয়ার লগ দেখা যাবে এবং ফ্রন্টএন্ডে সাকসেস নোটিফিকেশন আসবে।
