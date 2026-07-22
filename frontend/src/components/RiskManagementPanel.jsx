import React from 'react';

const RiskManagementPanel = ({ config, updateConfig }) => {
  // Calculate dynamic Risk/Reward Ratio
  const rrRatio = (config.takeProfit / (config.stopLoss || 1)).toFixed(2);
  const getRrColor = (ratio) => {
    if (ratio >= 3) return 'text-emerald-400';
    if (ratio >= 2) return 'text-blue-400';
    if (ratio >= 1) return 'text-yellow-400';
    return 'text-red-400';
  };

  return (
    <div className="bg-[#131722] border border-[#2B2B43] rounded-xl p-5 mb-6">
      <h3 className="text-lg font-semibold text-white mb-4 flex items-center">
        <span className="bg-[#f59e0b] w-2 h-6 rounded-sm mr-3"></span>
        Risk Management
      </h3>
      
      <div className="space-y-5">
        {/* Risk Per Trade */}
        <div>
          <label className="block text-sm font-medium text-gray-400 mb-2">Risk Per Trade (%)</label>
          <div className="relative">
            <input 
              type="number" 
              min="0.1" 
              max="100" 
              step="0.1"
              value={config.riskPerTrade}
              onChange={(e) => updateConfig({ ...config, riskPerTrade: parseFloat(e.target.value) || 0 })}
              className="w-full bg-[#0b0e14] border border-[#2B2B43] rounded-lg px-4 py-2.5 text-white focus:outline-none focus:border-[#f59e0b] transition-colors"
            />
            <span className="absolute right-4 top-2.5 text-gray-500">%</span>
          </div>
          <p className="text-xs text-gray-500 mt-1">Percentage of total balance to risk on a single trade.</p>
        </div>

        <div className="grid grid-cols-2 gap-4">
          {/* Stop Loss */}
          <div>
            <label className="block text-sm font-medium text-gray-400 mb-2">Stop Loss (%)</label>
            <div className="relative">
              <input 
                type="number" 
                min="0.1" 
                step="0.1"
                value={config.stopLoss}
                onChange={(e) => updateConfig({ ...config, stopLoss: parseFloat(e.target.value) || 0 })}
                className="w-full bg-[#0b0e14] border border-[#2B2B43] rounded-lg px-4 py-2.5 text-white focus:outline-none focus:border-[#ef4444] transition-colors"
              />
              <span className="absolute right-4 top-2.5 text-gray-500">%</span>
            </div>
          </div>

          {/* Take Profit */}
          <div>
            <label className="block text-sm font-medium text-gray-400 mb-2">Take Profit (%)</label>
            <div className="relative">
              <input 
                type="number" 
                min="0.1" 
                step="0.1"
                value={config.takeProfit}
                onChange={(e) => updateConfig({ ...config, takeProfit: parseFloat(e.target.value) || 0 })}
                className="w-full bg-[#0b0e14] border border-[#2B2B43] rounded-lg px-4 py-2.5 text-white focus:outline-none focus:border-[#10b981] transition-colors"
              />
              <span className="absolute right-4 top-2.5 text-gray-500">%</span>
            </div>
          </div>
        </div>

        {/* Risk / Reward Overview */}
        <div className="bg-[#0b0e14] rounded-lg p-3 flex justify-between items-center border border-[#2B2B43]/50">
          <span className="text-sm text-gray-400">Risk / Reward Ratio</span>
          <span className={`font-bold ${getRrColor(rrRatio)}`}>
            1 : {rrRatio}
          </span>
        </div>

      </div>
    </div>
  );
};

export default React.memo(RiskManagementPanel);
