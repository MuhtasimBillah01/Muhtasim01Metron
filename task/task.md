# Trading Strategy Builder Tasks

- `[x]` Update `BotConfig.jsx` with new state variables (Environment, Strategy, Risk).
  - `[x]` Add `tradingEnvironment` (Real/Paper) dropdown.
  - `[x]` Add state for Strategy Settings (Leverage, Margin Mode).
  - `[x]` Add state for Risk Management (Risk %, SL, TP).
- `[x]` Create `StrategySettingsPanel.jsx` component.
  - `[x]` Implement dynamic Leverage Slider (up to 2000x for Forex, 125x for Crypto).
  - `[x]` Implement Margin Mode (Cross/Isolated) toggle.
- `[x]` Create `RiskManagementPanel.jsx` component.
  - `[x]` Add Risk Per Trade % input.
  - `[x]` Add Stop Loss % and Take Profit % inputs.
  - `[x]` Calculate and display Risk/Reward ratio.
- `[x]` Refactor `IndicatorSettingsPanel.jsx`.
  - `[x]` Move from chart overlay to the main configuration column.
  - `[x]` Update styling to match the new modular panels.
- `[x]` Verify UI functionality in the browser.
