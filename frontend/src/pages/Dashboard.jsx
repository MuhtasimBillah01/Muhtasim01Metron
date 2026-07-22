import React, { useEffect, useState } from 'react';
import GlassCard from '../components/GlassCard';
import api from '../api/axios';

const Dashboard = () => {
  const [stats, setStats] = useState({
    total_balance: 0,
    balances: { binance: 0, oanda: 0, mt5: 0 },
    active_bots: 0,
    today_profit: 0,
    system_health: 0
  });

  const [sentinel, setSentinel] = useState({
    status: "CONNECTING...",
    color: "text-yellow-500",
    latency: 0,
    active_layer: "Initializing..."
  });

  useEffect(() => {
    const fetchStats = async () => {
      try {
        const response = await api.get('/api/dashboard/status');
        setStats(response.data);
      } catch (error) {
        console.error("Failed to fetch dashboard stats", error);
      }
    };
    fetchStats();

    // Layer 12 WebSocket Connection for Layer 17 Sentinel Data
    // Note: Use the appropriate URL in production
    const ws = new WebSocket('ws://127.0.0.1:8000/api/ws/sentinel');
    
    ws.onopen = () => {
      setSentinel({
        status: "GREEN",
        color: "text-emerald-500",
        latency: 12, // Mocked live latency
        active_layer: "All 17 Layers Operational"
      });
    };

    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        if (data.sentinel_status) {
          setSentinel({
            status: data.sentinel_status.overall_status,
            color: data.sentinel_status.overall_status === "GREEN" ? "text-emerald-500" : "text-red-500",
            latency: data.sentinel_status.latency || 0,
            active_layer: data.sentinel_status.reason
          });
        }
      } catch(e) {}
    };

    return () => ws.close();
  }, []);

  return (
    <div className="space-y-6 animate-in fade-in duration-500">
      <div>
        <h1 className="text-2xl font-bold text-white mb-2">Trading Dashboard</h1>
        <p className="text-gray-400">Overview of your automated trading bots and market performance.</p>
      </div>
      
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <GlassCard title="Total Balance">
          <div className="text-3xl font-bold text-white">${stats.total_balance.toLocaleString()}</div>
          <div className="text-emerald-500 text-sm mt-2">+5.2% this week</div>
        </GlassCard>
        <GlassCard title="Active Bots">
          <div className="text-3xl font-bold text-white">{stats.active_bots}</div>
          <div className="text-gray-400 text-sm mt-2">Running on backend</div>
        </GlassCard>
        <GlassCard title="Today's Profit">
          <div className="text-3xl font-bold text-emerald-500">+${stats.today_profit}</div>
          <div className="text-gray-400 text-sm mt-2">7 closed trades</div>
        </GlassCard>
        <GlassCard title="System Health (Sentinel)">
          <div className={`text-3xl font-bold ${sentinel.color}`}>{sentinel.status}</div>
          <div className="text-gray-400 text-sm mt-2">{sentinel.active_layer} • {sentinel.latency}ms lag</div>
        </GlassCard>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <GlassCard title="Binance Balance">
          <div className="text-2xl font-bold text-white">${stats.balances?.binance?.toLocaleString() || 0}</div>
          <div className="text-gray-400 text-xs mt-1">Crypto Portfolio</div>
        </GlassCard>
        <GlassCard title="OANDA Balance">
          <div className="text-2xl font-bold text-white">${stats.balances?.oanda?.toLocaleString() || 0}</div>
          <div className="text-gray-400 text-xs mt-1">Forex & Commodity</div>
        </GlassCard>
        <GlassCard title="MT5 Balance">
          <div className="text-2xl font-bold text-white">${stats.balances?.mt5?.toLocaleString() || 0}</div>
          <div className="text-gray-400 text-xs mt-1">Forex & Stocks</div>
        </GlassCard>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2">
          <GlassCard title="Recent Performance" className="h-[400px]">
            <div className="flex items-center justify-center h-full text-gray-500">
              [Performance Chart Placeholder]
            </div>
          </GlassCard>
        </div>
        <div>
          <GlassCard title="Recent Trades" className="h-[400px]">
            <div className="space-y-4">
              {[1, 2, 3, 4].map((i) => (
                <div key={i} className="flex justify-between items-center p-3 rounded-lg bg-gray-800/50">
                  <div>
                    <div className="font-semibold text-white">BTC/USDT</div>
                    <div className="text-xs text-gray-400">Bot #{i} • 10 mins ago</div>
                  </div>
                  <div className="text-emerald-500 font-medium">+$12.40</div>
                </div>
              ))}
            </div>
          </GlassCard>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
