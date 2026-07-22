import React, { useState, useEffect } from 'react';
import GlassCard from '../components/GlassCard';
import api from '../api/axios';
import { toast } from 'react-hot-toast';
import { CheckCircle2, XCircle } from 'lucide-react';

const Settings = () => {
  const [connectedPlatforms, setConnectedPlatforms] = useState([]);
  
  const [binanceKeys, setBinanceKeys] = useState({ api_key: '', api_secret: '' });
  const [oandaKeys, setOandaKeys] = useState({ api_key: '', account_id: '' });
  const [mt5Keys, setMt5Keys] = useState({ login: '', password: '', server: '' });

  useEffect(() => {
    fetchKeyStatus();
  }, []);

  const fetchKeyStatus = async () => {
    try {
      const response = await api.get('/api/keys/status');
      setConnectedPlatforms(response.data.connected_platforms);
    } catch (error) {
      console.error("Failed to fetch key status", error);
    }
  };

  const handleSaveBinance = async (e) => {
    e.preventDefault();
    try {
      await api.post('/api/keys', {
        platform: 'binance',
        api_key: binanceKeys.api_key,
        api_secret: binanceKeys.api_secret
      });
      toast.success('Binance Keys Saved Successfully');
      fetchKeyStatus();
      setBinanceKeys({ api_key: '', api_secret: '' });
    } catch (error) {
      toast.error('Failed to save Binance keys');
    }
  };

  const handleSaveOanda = async (e) => {
    e.preventDefault();
    try {
      await api.post('/api/keys', {
        platform: 'oanda',
        api_key: oandaKeys.api_key,
        api_secret: 'N/A',
        account_id: oandaKeys.account_id
      });
      toast.success('OANDA Keys Saved Successfully');
      fetchKeyStatus();
      setOandaKeys({ api_key: '', account_id: '' });
    } catch (error) {
      toast.error('Failed to save OANDA keys');
    }
  };

  const handleSaveMt5 = async (e) => {
    e.preventDefault();
    try {
      await api.post('/api/keys', {
        platform: 'mt5',
        api_key: mt5Keys.login,
        api_secret: mt5Keys.password,
        server: mt5Keys.server
      });
      toast.success('MT5 Credentials Saved Successfully');
      fetchKeyStatus();
      setMt5Keys({ login: '', password: '', server: '' });
    } catch (error) {
      toast.error('Failed to save MT5 credentials');
    }
  };

  const ConnectionBadge = ({ platform }) => {
    const isConnected = connectedPlatforms.includes(platform);
    return isConnected ? (
      <span className="flex items-center text-xs font-medium text-emerald-500 bg-emerald-500/10 px-2 py-1 rounded-full border border-emerald-500/20">
        <CheckCircle2 className="w-3 h-3 mr-1" /> Connected
      </span>
    ) : (
      <span className="flex items-center text-xs font-medium text-red-500 bg-red-500/10 px-2 py-1 rounded-full border border-red-500/20">
        <XCircle className="w-3 h-3 mr-1" /> Not Connected
      </span>
    );
  };

  return (
    <div className="space-y-6 animate-in fade-in duration-500 pb-10">
      <div>
        <h1 className="text-2xl font-bold text-white mb-2">System Settings</h1>
        <p className="text-gray-400">Configure your Broker API Keys and Exchange Connections.</p>
      </div>
      
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <GlassCard>
          <div className="flex justify-between items-center mb-4">
            <h3 className="text-lg font-semibold text-white">Binance (Crypto)</h3>
            <ConnectionBadge platform="binance" />
          </div>
          <form onSubmit={handleSaveBinance} className="space-y-4">
            <div>
              <label className="block text-sm text-gray-400 mb-1">API Key</label>
              <input 
                type="password" 
                placeholder="••••••••••••••••" 
                value={binanceKeys.api_key}
                onChange={e => setBinanceKeys({...binanceKeys, api_key: e.target.value})}
                className="w-full bg-gray-950 border border-gray-800 rounded-lg p-2.5 text-white outline-none focus:border-blue-500 transition-colors" 
              />
            </div>
            <div>
              <label className="block text-sm text-gray-400 mb-1">API Secret</label>
              <input 
                type="password" 
                placeholder="••••••••••••••••" 
                value={binanceKeys.api_secret}
                onChange={e => setBinanceKeys({...binanceKeys, api_secret: e.target.value})}
                className="w-full bg-gray-950 border border-gray-800 rounded-lg p-2.5 text-white outline-none focus:border-blue-500 transition-colors" 
              />
            </div>
            <button type="submit" className="w-full bg-blue-600 hover:bg-blue-500 text-white font-medium py-2 rounded-lg transition-colors">
              Save Binance Keys
            </button>
          </form>
        </GlassCard>

        <GlassCard>
          <div className="flex justify-between items-center mb-4">
            <h3 className="text-lg font-semibold text-white">OANDA (Forex / Commodity)</h3>
            <ConnectionBadge platform="oanda" />
          </div>
          <form onSubmit={handleSaveOanda} className="space-y-4">
            <div>
              <label className="block text-sm text-gray-400 mb-1">API Token</label>
              <input 
                type="password" 
                placeholder="••••••••••••••••" 
                value={oandaKeys.api_key}
                onChange={e => setOandaKeys({...oandaKeys, api_key: e.target.value})}
                className="w-full bg-gray-950 border border-gray-800 rounded-lg p-2.5 text-white outline-none focus:border-emerald-500 transition-colors" 
              />
            </div>
            <div>
              <label className="block text-sm text-gray-400 mb-1">Account ID</label>
              <input 
                type="text" 
                placeholder="e.g. 101-001-1234567-001" 
                value={oandaKeys.account_id}
                onChange={e => setOandaKeys({...oandaKeys, account_id: e.target.value})}
                className="w-full bg-gray-950 border border-gray-800 rounded-lg p-2.5 text-white outline-none focus:border-emerald-500 transition-colors" 
              />
            </div>
            <button type="submit" className="w-full bg-emerald-600 hover:bg-emerald-500 text-white font-medium py-2 rounded-lg transition-colors">
              Save OANDA Keys
            </button>
          </form>
        </GlassCard>

        <GlassCard>
          <div className="flex justify-between items-center mb-4">
            <h3 className="text-lg font-semibold text-white">MetaTrader 5 (MT5 / Exness)</h3>
            <ConnectionBadge platform="mt5" />
          </div>
          <form onSubmit={handleSaveMt5} className="space-y-4">
            <div>
              <label className="block text-sm text-gray-400 mb-1">Login (Account Number)</label>
              <input 
                type="text" 
                placeholder="e.g. 5432198" 
                value={mt5Keys.login}
                onChange={e => setMt5Keys({...mt5Keys, login: e.target.value})}
                className="w-full bg-gray-950 border border-gray-800 rounded-lg p-2.5 text-white outline-none focus:border-orange-500 transition-colors" 
              />
            </div>
            <div>
              <label className="block text-sm text-gray-400 mb-1">Password</label>
              <input 
                type="password" 
                placeholder="••••••••••••••••" 
                value={mt5Keys.password}
                onChange={e => setMt5Keys({...mt5Keys, password: e.target.value})}
                className="w-full bg-gray-950 border border-gray-800 rounded-lg p-2.5 text-white outline-none focus:border-orange-500 transition-colors" 
              />
            </div>
            <div>
              <label className="block text-sm text-gray-400 mb-1">Broker Server</label>
              <input 
                type="text" 
                placeholder="e.g. Exness-MT5Trial6" 
                value={mt5Keys.server}
                onChange={e => setMt5Keys({...mt5Keys, server: e.target.value})}
                className="w-full bg-gray-950 border border-gray-800 rounded-lg p-2.5 text-white outline-none focus:border-orange-500 transition-colors" 
              />
            </div>
            <button type="submit" className="w-full bg-orange-600 hover:bg-orange-500 text-white font-medium py-2 rounded-lg transition-colors">
              Save MT5 Credentials
            </button>
          </form>
        </GlassCard>

      </div>
    </div>
  );
};
export default Settings;
