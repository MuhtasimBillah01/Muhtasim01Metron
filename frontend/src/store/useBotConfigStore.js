import { create } from 'zustand';
import botApi from '../services/api/botApi';

const useBotConfigStore = create((set, get) => ({
  // Core Configuration
  symbol: 'BTC/USDT',
  marketType: 'crypto',
  exchange: 'binance',
  tradingMode: 'spot',
  tradingEnvironment: 'paper',

  // Complex Objects
  strategyConfig: {
    leverage: 10,
    marginMode: 'cross',
  },
  riskConfig: {
    riskPerTrade: 1.0,
    stopLoss: 2.0,
    takeProfit: 4.0,
  },
  indicatorConfig: {
    ema: { enabled: true, fast: 9, slow: 21 },
    bollinger: { enabled: false, period: 20, stdDev: 2 },
    smc: { enabled: true, volumeThreshold: 1.5, lookback: 20 },
  },

  // Actions
  setField: (field, value) => set({ [field]: value }),
  
  updateStrategyConfig: (newConfig) => set((state) => ({
    strategyConfig: { ...state.strategyConfig, ...newConfig }
  })),

  updateRiskConfig: (newConfig) => set((state) => ({
    riskConfig: { ...state.riskConfig, ...newConfig }
  })),

  updateIndicatorConfig: (key, value) => set((state) => ({
    indicatorConfig: {
      ...state.indicatorConfig,
      [key]: { ...state.indicatorConfig[key], ...value }
    }
  })),

  toggleIndicator: (key) => set((state) => ({
    indicatorConfig: {
      ...state.indicatorConfig,
      [key]: {
        ...state.indicatorConfig[key],
        enabled: !state.indicatorConfig[key].enabled
      }
    }
  })),

  // setMarketProfile is deprecated in favor of UniversalSymbolSelector handling all dimensions
  setMarketProfile: (marketType) => {
    // Left for backwards compatibility if needed elsewhere
  },

  // API Call
  deployBot: async () => {
    const state = get();
    const payload = {
      symbol: state.symbol,
      marketType: state.marketType,
      exchange: state.exchange,
      tradingMode: state.tradingMode,
      tradingEnvironment: state.tradingEnvironment,
      strategyConfig: state.strategyConfig,
      riskConfig: state.riskConfig,
      indicatorConfig: state.indicatorConfig
    };
    
    // Call the API
    const response = await botApi.deployConfig(payload);
    return response;
  }
}));

export default useBotConfigStore;
