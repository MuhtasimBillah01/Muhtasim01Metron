# Market Data Engine (ডোমেইন মডিউল)

এই প্যাকেজটি আমাদের সিস্টেমের ট্রাফিক কন্ট্রোলার হিসেবে কাজ করে। এর মূল কাজ হলো বিভিন্ন এক্সচেঞ্জ (Binance, MT5, Oanda, YFinance) এবং মার্কেট টাইপ (Crypto, Forex, Commodity, Stock) এর ডেটা সিঙ্ক করা, পার্স করা এবং সঠিক রুটে ট্রান্সফার করা।

## ইউনিভার্সাল সিম্বল রুলস (Universal Symbol Rules)

পুরো সিস্টেমে (ডাটাবেস এবং ফ্রন্টএন্ড) আমরা একটি **1000% Modular**, ইউনিফায়েড **Base/Quote** রুলস মেনে চলি। ফ্রন্টএন্ড থেকে এই ইউনিফায়েড সিম্বলটি রিকোয়েস্ট করা হলে, Market Data Engine সেটিকে রিয়েল-টাইমে নির্দিষ্ট এক্সচেঞ্জের (যেমন Binance, CCXT, বা MT5) নিজস্ব ফরম্যাটে ট্রান্সলেট করে নেয়।

### ফরম্যাট ম্যাপিং (Format Mapping)
| মার্কেট | মোড | ইউনিফায়েড সিম্বল (DB/UI) | ব্যাকএন্ড ট্রান্সলেশন (API/WS) |
| :--- | :--- | :--- | :--- |
| **Crypto** | Spot | `BTC/USDT` | Binance WS: `btcusdt`, CCXT: `BTC/USDT` |
| **Crypto** | Futures | `BTC/USDT:USDT` | Binance WS: `btcusdt` (fstream), CCXT: `BTC/USDT:USDT` |
| **Commodity** | Metals | `XAU/USDT:USDT` | Binance Futures, MT5 |
| **Forex** | Standard | `EUR/USD` | Oanda: `EUR_USD`, YFinance: `EURUSD=X` |
| **Stock** | Equities | `AAPL` | MT5: `AAPL`, YFinance: `AAPL` |

## মাল্টি-অ্যাসেট ইন্টেলিজেন্স (Multi-Asset Intelligence)
আমাদের ব্যাকগ্রাউন্ড জব যখন `fetch_and_sync_symbols()` রান করে এক্সচেঞ্জ থেকে সিম্বল ফেচ করে, তখন এই ইঞ্জিন অত্যন্ত ইন্টেলিজেন্টলি বুঝতে পারে কোনটি কোন অ্যাসেট। যেমন, Binance ফিউচার মার্কেট থেকে যখন ডাটা আসে, তখন সে নিজে থেকেই `GOLD` বা `SILVER` কে ক্রিপ্টো না ধরে **Commodity** হিসেবে মার্ক করে। 

এর ফলে ফ্রন্টএন্ডের `UniversalAssetManager` এ ইউজার যখন গোল্ড বা সিলভার লিখে সার্চ করে, তখন সেগুলোকে পারফেক্টভাবে "Commodity" ক্যাটাগরিতে শো করানো সম্ভব হয়!
