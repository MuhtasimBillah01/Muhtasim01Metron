import React from 'react';
import GlassCard from '../components/GlassCard';

const MLMaintenance = () => {
  return (
    <div className="space-y-6 animate-in fade-in duration-500">
      <div>
        <h1 className="text-2xl font-bold text-white mb-2">ML Maintenance</h1>
        <p className="text-gray-400">Manage weight files and model retraining operations.</p>
      </div>
      <GlassCard title="Weight Files Repository">
        <div className="text-gray-400">Weight files list will go here...</div>
      </GlassCard>
    </div>
  );
};
export default MLMaintenance;
