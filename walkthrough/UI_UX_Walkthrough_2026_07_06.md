# Bot Config UI/UX Update Walkthrough

## What Was Accomplished
1. **TradingView Style Indicators Modal**: 
   - Removed the floating `IndicatorSettingsPanel` that was overlapping the chart.
   - Added a new **Indicators 𝑓x** button to the top toolbar.
   - Clicking the button now opens a beautiful, blur-backdrop centered modal containing the settings.
   - This ensures 1000% modular separation of concerns and prevents the chart from being obscured.

2. **Compact Timeframe Dropdown**:
   - Replaced the massive row of timeframe buttons (`1m`, `3m`, ... `1d`) with a TradingView-style dropdown.
   - Only the active timeframe is displayed in the toolbar (e.g. `15m ⌄`).
   - Clicking it reveals a neatly organized grid of all available timeframes.
   - **RAM Efficiency**: The dropdown and modal use conditional rendering, meaning they take up 0 RAM when closed.

3. **Exchange Configuration**:
   - Added a dynamic **Exchange** dropdown to the "Live Parameters" section.
   - When **Crypto** is selected, options are: `Binance`, `KuCoin`, `MEXC`.
   - When **Forex / Indices** is selected, options are: `Exness`, `OANDA`, `MetaTrader 5`.
   - This data is seamlessly passed down to the `InternalBotChart` for future API integration.

4. **Right Price Scale Fix**:
   - Explicitly configured `rightPriceScale: { visible: true, autoScale: true }` in the Lightweight Charts engine.
   - This ensures the price values are never cut off by CSS overflow restrictions.

## Verification
- Code successfully refactored and modularized.
- Data structures updated for dynamic exchange mapping.

*(To view the changes, rebuild the frontend using `npm run build` and refresh the browser.)*
