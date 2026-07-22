import React from 'react';
import GlassCard from '../components/GlassCard';

const Sentiment = () => {
  return (
    <div className="space-y-6 animate-in fade-in duration-500">
      <div>
        <h1 className="text-2xl font-bold text-white mb-2">Market Sentiment</h1>
        <p className="text-gray-400">Analysis across crypto, forex, commodities, and stocks.</p>
      </div>
      <GlassCard title="Global Fear & Greed Index">
        <div className="text-gray-400">Sentiment gauges will go here...</div>
      </GlassCard>
    </div>
  );
};
export default Sentiment;
