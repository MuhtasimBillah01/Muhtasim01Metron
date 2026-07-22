import React, { useEffect, Suspense, useCallback } from 'react';
import toast, { Toaster } from 'react-hot-toast';
import GlassCard from '../components/GlassCard';
import { UniversalSymbolSelector } from '../modules/UniversalAssetManager';
import StrategySettingsPanel from '../components/StrategySettingsPanel';
import RiskManagementPanel from '../components/RiskManagementPanel';
import IndicatorSettingsPanel from '../components/IndicatorSettingsPanel';
import useBotConfigStore from '../store/useBotConfigStore';
import { Play } from 'lucide-react';

// Lazy load the heavy chart component
const InternalBotChart = React.lazy(() => import('../components/InternalBotChart'));

const BotConfig = () => {
  // Zustand State hooks
  const symbol = useBotConfigStore((state) => state.symbol);
  const marketType = useBotConfigStore((state) => state.marketType);
  const exchange = useBotConfigStore((state) => state.exchange);
  const tradingMode = useBotConfigStore((state) => state.tradingMode);
  const tradingEnvironment = useBotConfigStore((state) => state.tradingEnvironment);
  
  const strategyConfig = useBotConfigStore((state) => state.strategyConfig);
  const riskConfig = useBotConfigStore((state) => state.riskConfig);
  const indicatorConfig = useBotConfigStore((state) => state.indicatorConfig);
  
  const setField = useBotConfigStore((state) => state.setField);
  const setMarketProfile = useBotConfigStore((state) => state.setMarketProfile);
  const updateStrategyConfig = useBotConfigStore((state) => state.updateStrategyConfig);
  const updateRiskConfig = useBotConfigStore((state) => state.updateRiskConfig);
  const updateIndicatorConfig = useBotConfigStore((state) => state.updateIndicatorConfig);
  const toggleIndicator = useBotConfigStore((state) => state.toggleIndicator);
  const deployBot = useBotConfigStore((state) => state.deployBot);

  // Callbacks to prevent sub-component re-renders
  const handleMarketTypeChange = useCallback((e) => {
    setMarketProfile(e.target.value);
  }, [setMarketProfile]);

  const handleDeploy = async () => {
    try {
      toast.loading("Deploying bot configuration...", { id: 'deploy' });
      const res = await deployBot();
      toast.success(`Bot deployed successfully! ID: ${res.id}`, { id: 'deploy' });
    } catch (err) {
      toast.error("Failed to deploy bot. Check console.", { id: 'deploy' });
    }
  };

  return (
    <div className="space-y-6 animate-in fade-in duration-500 min-h-screen flex flex-col relative">
      <Toaster position="top-right" />
      <div>
        <h1 className="text-3xl font-bold text-white tracking-wide mb-2">Bot Configuration</h1>
        <p className="text-gray-400">Configure parameters and monitor real-time AI data flow.</p>
      </div>
      
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 flex-1">
        
        {/* Left Column: Config Form */}
        <div className="lg:col-span-1 space-y-6">
          <GlassCard title="Live Parameters">
            <div className="space-y-4">
              <div className="relative z-50">
                <label className="block text-sm font-medium text-gray-400 mb-2">Trading Asset (Universal)</label>
                <UniversalSymbolSelector 
                  value={symbol} 
                  marketType={marketType}
                  exchange={exchange}
                  tradingMode={tradingMode}
                  onChange={(newSymbol, newMarketType, newExchange, newMode) => {
                    setField('symbol', newSymbol);
                    setField('marketType', newMarketType);
                    setField('exchange', newExchange);
                    setField('tradingMode', newMode);
                  }} 
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-400 mb-2">Trading Environment</label>
                <select 
                  value={tradingEnvironment}
                  onChange={(e) => setField('tradingEnvironment', e.target.value)}
                  className="w-full bg-[#131722] border border-[#2B2B43] rounded-lg px-4 py-2.5 text-white focus:outline-none focus:border-[#2962ff] transition-colors mb-4"
                >
                  <option value="paper">Paper Trading (Simulated)</option>
                  <option value="real">Real Trading (Live Funds)</option>
                </select>
              </div>
            </div>
          </GlassCard>

          <StrategySettingsPanel 
            marketType={marketType} 
            config={strategyConfig} 
            updateConfig={updateStrategyConfig} 
          />

          <RiskManagementPanel 
            config={riskConfig} 
            updateConfig={updateRiskConfig} 
          />

          <div className="w-full">
            <IndicatorSettingsPanel 
              config={indicatorConfig} 
              updateConfig={updateIndicatorConfig} 
              toggleIndicator={toggleIndicator} 
            />
          </div>

          <button 
            onClick={handleDeploy}
            className="w-full bg-gradient-to-r from-green-500 to-green-600 hover:from-green-600 hover:to-green-700 text-white font-bold py-4 px-6 rounded-xl shadow-lg hover:shadow-green-500/30 transition-all flex items-center justify-center gap-2 mt-6"
          >
            <Play size={20} /> Deploy Strategy to Engine
          </button>

        </div>

        {/* Right Column: Advanced Live Charting Engine with Lazy Loading */}
        <div className="lg:col-span-2 h-[600px] lg:min-h-[700px]">
          <Suspense fallback={<div className="w-full h-full flex items-center justify-center text-gray-400 bg-[#131722]/50 rounded-xl border border-[#2B2B43]">Loading Chart Engine...</div>}>
            <InternalBotChart 
              symbol={symbol} 
              marketType={marketType} 
              exchange={exchange} 
              indicatorConfig={indicatorConfig}
              setIndicatorConfig={(updater) => {
                // To support functional state updates if InternalBotChart uses them
                if (typeof updater === 'function') {
                  const newState = updater(indicatorConfig);
                  // Manually sync changes to zustand if needed, but for now just pass keys
                  Object.keys(newState).forEach(key => updateIndicatorConfig(key, newState[key]));
                } else {
                  Object.keys(updater).forEach(key => updateIndicatorConfig(key, updater[key]));
                }
              }}
            />
          </Suspense>
        </div>

      </div>
    </div>
  );
};

export default React.memo(BotConfig);
