import React from 'react';
import GlassCard from '../components/GlassCard';

const Backtesting = () => {
  return (
    <div className="space-y-6 animate-in fade-in duration-500">
      <div>
        <h1 className="text-2xl font-bold text-white mb-2">Strategy Backtesting</h1>
        <p className="text-gray-400">Test your algorithms on historical data before deploying.</p>
      </div>
      <GlassCard title="Backtest Configuration">
        <div className="text-gray-400">Configuration form will go here...</div>
      </GlassCard>
    </div>
  );
};
export default Backtesting;
