- `[x]` **Phase 1: Backend Domain Engine (`market_data_engine`)**
  - `[x]` Create directory `backend/market_data_engine/` and `clients/`.
  - `[x]` Create `README.md` explaining Binance multi-asset rules and CCXT Spot/Futures structure.
  - `[x]` Create `__init__.py` to export router.
  - `[x]` Create `symbol_sync.py` with multi-asset intelligence (differentiating Crypto vs Commodity for Binance).
  - `[x]` Move `BinanceClient`, `MT5Client`, `OandaClient`, `YFinanceClient` into `clients.py` with normalized symbol logic.
  - `[x]` Update `backend/main.py` imports and `websocket_chart_endpoint` to route `BTC/USDT:USDT` vs `BTC/USDT`.

- `[x]` **Phase 2: Frontend Feature Module (`UniversalAssetManager`)**
  - `[x]` Create directory `frontend/src/modules/UniversalAssetManager/`, `components/`, and `store/`.
  - `[x]` Create `README.md` explaining the reusability and unified format.
  - `[x]` Create `store/useAssetStore.js` (Zustand) for caching fetched symbols from backend.
  - `[x]` Create `components/UniversalSymbolSelector.jsx` (Auto-complete with categorization).
  - `[x]` Export via `index.js`.

- `[x]` **Phase 3: Integration & Testing**
  - `[x]` Refactor `BotConfig.jsx` to use `<UniversalSymbolSelector />`.
  - `[x]` Refactor `useBotConfigStore.js` to rely on the unified `symbol` field.
  - `[x]` Refactor `useChartEngine.js` to ensure the correct symbol string is sent to the backend.
  - `[/]` Trigger DB sync and verify UI auto-complete shows categorized symbols. (User needs to run Docker)
