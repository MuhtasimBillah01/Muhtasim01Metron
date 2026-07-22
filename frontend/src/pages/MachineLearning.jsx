import React from 'react';
import GlassCard from '../components/GlassCard';

const MachineLearning = () => {
  return (
    <div className="space-y-6 animate-in fade-in duration-500">
      <div>
        <h1 className="text-2xl font-bold text-white mb-2">Machine Learning Models</h1>
        <p className="text-gray-400">Configure parameters, algorithms, and training data.</p>
      </div>
      <GlassCard title="Model Training">
        <div className="text-gray-400">ML configuration will go here...</div>
      </GlassCard>
    </div>
  );
};
export default MachineLearning;
