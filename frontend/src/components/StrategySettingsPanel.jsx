import React from 'react';
import DynamicMTFPanel from './DynamicMTFPanel';

const StrategySettingsPanel = ({ marketType, config, updateConfig }) => {
  // Dynamic Leverage limits based on Market Type (Proper Data Structure)
  const getLeverageLimits = (type) => {
    switch(type) {
      case 'crypto': return { max: 125, default: 10, marks: [1, 25, 50, 75, 125] };
      case 'forex': return { max: 2000, default: 100, marks: [1, 500, 1000, 2000] };
      case 'stock': return { max: 50, default: 5, marks: [1, 10, 20, 50] };
      case 'commodity': return { max: 200, default: 20, marks: [1, 50, 100, 200] };
      default: return { max: 100, default: 10, marks: [1, 50, 100] };
    }
  };

  const limits = getLeverageLimits(marketType);

  // Ensure current leverage doesn't exceed new max when market type changes
  React.useEffect(() => {
    if (config.leverage > limits.max) {
      updateConfig({ ...config, leverage: limits.max });
    }
  }, [marketType, limits.max, config, updateConfig]);

  return (
    <div className="bg-[#131722] border border-[#2B2B43] rounded-xl p-5 mb-6">
      <h3 className="text-lg font-semibold text-white mb-4 flex items-center">
        <span className="bg-[#2962ff] w-2 h-6 rounded-sm mr-3"></span>
        Strategy Settings
      </h3>
      
      {/* Margin Mode Selection */}
      <div className="mb-6">
        <label className="block text-sm font-medium text-gray-400 mb-3">Margin Mode</label>
        <div className="flex bg-[#0b0e14] rounded-lg p-1">
          <button 
            onClick={() => updateConfig({ ...config, marginMode: 'cross' })}
            className={`flex-1 py-2 text-sm font-medium rounded-md transition-all duration-300 ${config.marginMode === 'cross' ? 'bg-[#2962ff] text-white shadow-lg' : 'text-gray-400 hover:text-gray-200'}`}
          >
            Cross Margin
          </button>
          <button 
            onClick={() => updateConfig({ ...config, marginMode: 'isolated' })}
            className={`flex-1 py-2 text-sm font-medium rounded-md transition-all duration-300 ${config.marginMode === 'isolated' ? 'bg-[#2962ff] text-white shadow-lg' : 'text-gray-400 hover:text-gray-200'}`}
          >
            Isolated
          </button>
        </div>
      </div>

      {/* Leverage Slider */}
      <div>
        <div className="flex justify-between items-center mb-2">
          <label className="block text-sm font-medium text-gray-400">Leverage</label>
          <span className="text-[#2962ff] font-bold bg-[#2962ff]/10 px-2 py-0.5 rounded text-sm">{config.leverage}x</span>
        </div>
        <input 
          type="range" 
          min="1" 
          max={limits.max} 
          value={config.leverage}
          onChange={(e) => updateConfig({ ...config, leverage: parseInt(e.target.value) })}
          className="w-full h-2 bg-[#2B2B43] rounded-lg appearance-none cursor-pointer accent-[#2962ff] outline-none"
        />
        <div className="flex justify-between text-xs text-gray-500 mt-2">
          {limits.marks.map((mark) => (
            <span key={mark} className="cursor-pointer hover:text-white transition-colors" onClick={() => updateConfig({ ...config, leverage: mark })}>
              {mark}x
            </span>
          ))}
        </div>
      </div>

      {/* Integrate the MTF Configuration Panel here */}
      <div className="mt-8">
        <DynamicMTFPanel 
          symbol={config.symbol}
          onApplyConfig={(mtfConfig) => updateConfig({ ...config, mtfConfig })}
        />
      </div>

    </div>
  );
};

export default React.memo(StrategySettingsPanel);
