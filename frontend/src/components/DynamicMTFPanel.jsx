import React, { useState } from 'react';
import GlassCard from './GlassCard';

/**
 * DynamicMTFPanel
 * 1000% Modular UI component for configuring Multi-Timeframe logic.
 * Designed to be injected into the Bot Configuration Page or the Chart Sidebar.
 */
const DynamicMTFPanel = ({ symbol, onApplyConfig }) => {
    const [startTime, setStartTime] = useState('');
    const [endTime, setEndTime] = useState('');
    const [interval, setInterval] = useState(1);
    const [aiSuggestion, setAiSuggestion] = useState(null);
    const [loading, setLoading] = useState(false);

    // Real API call to our ai_suggester.py backend
    const fetchAiSuggestion = async () => {
        if (!symbol) {
            alert("Please select a symbol first!");
            return;
        }
        setLoading(true);
        try {
            const response = await fetch(`http://localhost:8000/api/bots/ai-suggestion/${symbol}`);
            if (!response.ok) throw new Error("Backend error");
            const data = await response.json();
            
            setAiSuggestion({
                interval: data.interval,
                volatility_score: data.volatility_score,
                reason: data.reason
            });
            setInterval(data.interval); // Auto-apply suggestion
        } catch (err) {
            console.error("AI Suggester Error:", err);
            alert("Could not reach AI Engine backend. Make sure FastAPI is running.");
        } finally {
            setLoading(false);
        }
    };

    const handleApply = () => {
        if (onApplyConfig) {
            onApplyConfig({ startTime, endTime, interval });
        }
    };

    return (
        <GlassCard>
            <div className="p-4 flex flex-col gap-4 text-white">
                <h3 className="text-lg font-bold text-[#e0e0e0] border-b border-gray-600 pb-2">Dynamic MTF Configuration</h3>
                
                <div className="flex flex-col gap-2">
                    <label className="text-sm text-gray-300">Analysis Start Time</label>
                    <input 
                        type="datetime-local" 
                        className="bg-[#2c2c2e] p-2 rounded border border-gray-600 focus:outline-none focus:border-[#4da6ff]"
                        value={startTime}
                        onChange={(e) => setStartTime(e.target.value)}
                    />
                </div>

                <div className="flex flex-col gap-2">
                    <label className="text-sm text-gray-300">Analysis End Time</label>
                    <input 
                        type="datetime-local" 
                        className="bg-[#2c2c2e] p-2 rounded border border-gray-600 focus:outline-none focus:border-[#4da6ff]"
                        value={endTime}
                        onChange={(e) => setEndTime(e.target.value)}
                    />
                </div>

                <button 
                    onClick={fetchAiSuggestion}
                    className="mt-2 p-2 bg-gradient-to-r from-purple-500 to-indigo-600 hover:from-purple-600 hover:to-indigo-700 rounded text-white font-semibold transition-all shadow-lg"
                >
                    {loading ? "Analyzing Volatility..." : "Get AI Suggestion"}
                </button>

                {aiSuggestion && (
                    <div className="mt-2 p-3 bg-[#3a3a3c] rounded border-l-4 border-yellow-400">
                        <p className="text-yellow-400 font-bold mb-1">🔥 Best Time Interval: {aiSuggestion.interval}m</p>
                        <p className="text-sm text-gray-300">{aiSuggestion.reason}</p>
                    </div>
                )}

                <div className="flex flex-col gap-2 mt-2">
                    <label className="text-sm text-gray-300">Execution Interval (Minutes)</label>
                    <input 
                        type="number" 
                        className="bg-[#2c2c2e] p-2 rounded border border-gray-600 focus:outline-none focus:border-[#4da6ff]"
                        value={interval}
                        onChange={(e) => setInterval(Number(e.target.value))}
                        min="1"
                    />
                </div>

                <button 
                    onClick={handleApply}
                    className="mt-4 p-2 bg-[#4da6ff] hover:bg-[#3388ff] rounded text-white font-bold transition-colors"
                >
                    Apply Config
                </button>
            </div>
        </GlassCard>
    );
};

export default DynamicMTFPanel;
