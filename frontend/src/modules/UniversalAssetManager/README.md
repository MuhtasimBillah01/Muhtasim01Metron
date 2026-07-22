# Universal Asset Manager (Domain Module)

This Feature-Sliced module encapsulates all logic, UI components, and state management required for Market Symbol Selection.

## 🎯 Purpose (Why?)
Instead of hardcoding symbol selection logic inside `BotConfig.jsx` or any specific page, this module provides a **1000% Modular**, reusable Drop-in component that can be used ANYWHERE in the app (e.g., Backtesting, ML Dashboard, Paper Trading).

## 🚀 How to use
```jsx
import { UniversalSymbolSelector } from '../modules/UniversalAssetManager';

function MyPage() {
   // The component handles its own state, API fetching, and caching!
   return <UniversalSymbolSelector 
             onSelect={(symbol, marketType, exchange, mode) => {
                 console.log("Selected:", symbol);
             }} 
          />
}
```

## 🧠 Internal Rules
- **Crypto Spot:** `BTC/USDT`
- **Crypto Futures:** `BTC/USDT:USDT` (Binance USDS-M)
- **Commodities:** `XAU/USD` (Oanda) or `XAU/USDT:USDT` (Binance Futures)
- **Stocks:** `AAPL`

This module automatically fetches all available symbols from `/api/market/symbols` and categorizes them properly in the dropdown.
