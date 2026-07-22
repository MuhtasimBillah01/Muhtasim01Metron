import React from 'react';

const IndicatorSettingsPanel = ({ config, updateConfig, toggleIndicator }) => {
  return (
    <div className="bg-[#131722] border border-[#2B2B43] rounded-xl p-5 mb-6 w-full text-sm text-gray-200">
      <h3 className="text-lg font-semibold text-white mb-4 flex items-center border-b border-[#2B2B43] pb-3">
        <span className="bg-[#10b981] w-2 h-6 rounded-sm mr-3"></span>
        Entry Strategy (Indicators)
      </h3>
      
      {/* EMA Config */}
      <div className="mb-4">
        <div className="flex items-center justify-between mb-2">
          <label className="font-medium text-gray-300">EMA Cross</label>
          <button 
            onClick={() => toggleIndicator('ema')}
            className={`w-8 h-4 rounded-full transition-colors relative ${config.ema.enabled ? 'bg-blue-500' : 'bg-gray-700'}`}
          >
            <div className={`absolute top-0.5 left-0.5 w-3 h-3 rounded-full bg-white transition-transform ${config.ema.enabled ? 'translate-x-4' : ''}`} />
          </button>
        </div>
        {config.ema.enabled && (
          <div className="flex space-x-2">
            <div>
              <span className="text-xs text-gray-500 block mb-1">Fast</span>
              <input 
                type="number" 
                value={config.ema.fast} 
                onChange={e => updateConfig('ema', { fast: parseInt(e.target.value) || 9 })}
                className="w-full bg-gray-950 border border-gray-800 rounded p-1 text-center"
              />
            </div>
            <div>
              <span className="text-xs text-gray-500 block mb-1">Slow</span>
              <input 
                type="number" 
                value={config.ema.slow} 
                onChange={e => updateConfig('ema', { slow: parseInt(e.target.value) || 21 })}
                className="w-full bg-gray-950 border border-gray-800 rounded p-1 text-center"
              />
            </div>
          </div>
        )}
      </div>

      {/* Bollinger Config */}
      <div className="mb-4">
        <div className="flex items-center justify-between mb-2">
          <label className="font-medium text-gray-300">Bollinger Bands</label>
          <button 
            onClick={() => toggleIndicator('bollinger')}
            className={`w-8 h-4 rounded-full transition-colors relative ${config.bollinger.enabled ? 'bg-blue-500' : 'bg-gray-700'}`}
          >
            <div className={`absolute top-0.5 left-0.5 w-3 h-3 rounded-full bg-white transition-transform ${config.bollinger.enabled ? 'translate-x-4' : ''}`} />
          </button>
        </div>
        {config.bollinger.enabled && (
          <div className="flex space-x-2">
            <div>
              <span className="text-xs text-gray-500 block mb-1">Period</span>
              <input 
                type="number" 
                value={config.bollinger.period} 
                onChange={e => updateConfig('bollinger', { period: parseInt(e.target.value) || 20 })}
                className="w-full bg-gray-950 border border-gray-800 rounded p-1 text-center"
              />
            </div>
            <div>
              <span className="text-xs text-gray-500 block mb-1">StdDev</span>
              <input 
                type="number" 
                step="0.1"
                value={config.bollinger.stdDev} 
                onChange={e => updateConfig('bollinger', { stdDev: parseFloat(e.target.value) || 2.0 })}
                className="w-full bg-gray-950 border border-gray-800 rounded p-1 text-center"
              />
            </div>
          </div>
        )}
      </div>

      {/* SMC Config */}
      <div>
        <div className="flex items-center justify-between mb-2">
          <label className="font-medium text-gray-300">SMC (OB/FVG)</label>
          <button 
            onClick={() => toggleIndicator('smc')}
            className={`w-8 h-4 rounded-full transition-colors relative ${config.smc.enabled ? 'bg-emerald-500' : 'bg-gray-700'}`}
          >
            <div className={`absolute top-0.5 left-0.5 w-3 h-3 rounded-full bg-white transition-transform ${config.smc.enabled ? 'translate-x-4' : ''}`} />
          </button>
        </div>
        {config.smc.enabled && (
          <div className="flex flex-col space-y-2">
            <div>
              <span className="text-xs text-gray-500 flex justify-between mb-1">
                <span>Volume Threshold</span>
                <span className="text-emerald-500">{config.smc.volumeThreshold}x</span>
              </span>
              <input 
                type="range" 
                min="1.0" max="4.0" step="0.1"
                value={config.smc.volumeThreshold} 
                onChange={e => updateConfig('smc', { volumeThreshold: parseFloat(e.target.value) })}
                className="w-full accent-emerald-500"
              />
            </div>
            <div>
              <span className="text-xs text-gray-500 block mb-1">Lookback (Candles)</span>
              <input 
                type="number" 
                value={config.smc.lookback} 
                onChange={e => updateConfig('smc', { lookback: parseInt(e.target.value) || 20 })}
                className="w-full bg-gray-950 border border-gray-800 rounded p-1 text-center"
              />
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default React.memo(IndicatorSettingsPanel);
