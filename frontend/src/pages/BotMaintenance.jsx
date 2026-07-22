import React from 'react';
import GlassCard from '../components/GlassCard';

const BotMaintenance = () => {
  return (
    <div className="space-y-6 animate-in fade-in duration-500">
      <div>
        <h1 className="text-2xl font-bold text-white mb-2">Bot Maintenance</h1>
        <p className="text-gray-400">Monitor and maintain all deployed trading bots.</p>
      </div>
      <GlassCard title="Deployed Bots Status">
        <div className="text-gray-400">List of running bots will go here...</div>
      </GlassCard>
    </div>
  );
};
export default BotMaintenance;
