# Tasks: Indicator Engine (Phase 5)

- `[x]` ১. Web Worker Infrastructure তৈরি করা
  - `[x]` `src/workers/indicatorWorker.js` (Dispatcher) তৈরি করা।
  - `[x]` `src/hooks/useIndicatorEngine.js` (React Bridge) তৈরি করা।
- `[x]` ২. Modular Indicator লজিক (Strategy Pattern) তৈরি করা
  - `[x]` `src/workers/indicators/ema.js`
  - `[x]` `src/workers/indicators/bollinger.js`
  - `[x]` `src/workers/indicators/smc.js` (Smart Money Concepts - OB/FVG)
- `[x]` ৩. UI/UX: Indicator Settings Panel
  - `[x]` `src/components/IndicatorSettingsPanel.jsx` তৈরি করা।
  - `[x]` ইউজারের ডায়নামিক ইনপুট (Context/State) হ্যান্ডেল করা।
- `[x]` ৪. Lightweight Charts Integration
  - `[x]` `InternalBotChart.jsx` ফাইলে Worker থেকে আসা ডেটা (Lines/Markers) রেন্ডার করা।
- `[x]` ৫. Final Testing & Verification
  - `[x]` Zero-Lag পারফরম্যান্স টেস্ট করা।
  - `[x]` ভেরিফিকেশন স্ক্রিপ্ট চালিয়ে চেক করা।
