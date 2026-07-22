import React, { useState, useEffect } from 'react';
import { AdvancedRealTimeChart } from 'react-ts-tradingview-widgets';
import GlassCard from '../components/GlassCard';
import api from '../api/axios';
import { toast } from 'react-hot-toast';

const Charting = () => {
  const [symbol, setSymbol] = useState('BINANCE:BTCUSDT');
  const [market, setMarket] = useState('crypto');
  const [inputSymbol, setInputSymbol] = useState('BTCUSDT');

  // Trigger backend data subscription whenever symbol changes
  useEffect(() => {
    const subscribeData = async () => {
      try {
        const cleanSymbol = symbol.split(':')[1] || symbol;
        const res = await api.post('/api/data/subscribe', {
          market: market,
          symbol: cleanSymbol,
          timeframe: "1h"
        });
        console.log("Subscription status:", res.data);
      } catch (err) {
        console.error("Failed to subscribe to data", err);
      }
    };
    subscribeData();
  }, [symbol, market]);

  const handleSearch = (e) => {
    e.preventDefault();
    if (!inputSymbol) return;
    
    let formattedSymbol = inputSymbol.toUpperCase();
    let detectedMarket = 'crypto';
    
    // Simple heuristic for demo: if it has USD or EUR, assume forex if it's not a known crypto.
    // TradingView format: EXCHANGE:SYMBOL. E.g., BINANCE:BTCUSDT, OANDA:EURUSD, NASDAQ:AAPL
    if (formattedSymbol.length === 6 && (formattedSymbol.endsWith('USD') || formattedSymbol.endsWith('EUR') || formattedSymbol.endsWith('JPY') || formattedSymbol.endsWith('GBP'))) {
        if (formattedSymbol !== 'BTCUSD' && formattedSymbol !== 'ETHUSD') {
            formattedSymbol = `OANDA:${formattedSymbol}`;
            detectedMarket = 'forex';
        } else {
            formattedSymbol = `BINANCE:${formattedSymbol}T`; // append T for USDT
        }
    } else if (formattedSymbol.endsWith('USDT')) {
        formattedSymbol = `BINANCE:${formattedSymbol}`;
        detectedMarket = 'crypto';
    } else {
        // Assume stock if no specific crypto/forex formatting
        formattedSymbol = `NASDAQ:${formattedSymbol}`;
        detectedMarket = 'stock';
    }

    setSymbol(formattedSymbol);
    setMarket(detectedMarket);
    toast.success(`Switched to ${formattedSymbol}`);
  };

  return (
    <div className="space-y-6 animate-in fade-in duration-500 h-full flex flex-col">
      <div className="flex justify-between items-end">
        <div>
          <h1 className="text-2xl font-bold text-white mb-2">Advanced Charting</h1>
          <p className="text-gray-400">Real-time market data across Crypto, Forex, Commodity, and Stocks.</p>
        </div>
        <form onSubmit={handleSearch} className="flex space-x-2">
          <input 
            type="text" 
            value={inputSymbol}
            onChange={(e) => setInputSymbol(e.target.value)}
            placeholder="Symbol (e.g. BTCUSDT, EURUSD, AAPL)" 
            className="bg-gray-900 border border-gray-700 text-white px-4 py-2 rounded focus:outline-none focus:border-blue-500 w-64 uppercase"
          />
          <button type="submit" className="bg-blue-600 hover:bg-blue-500 text-white px-4 py-2 rounded transition-colors">
            Load Chart
          </button>
        </form>
      </div>

      <GlassCard className="flex-1 min-h-[700px] p-0 overflow-hidden">
        <AdvancedRealTimeChart 
            symbol={symbol}
            theme="dark"
            autosize={true}
            interval="60" // Default 1 hour
            timezone="Etc/UTC"
            style="1" // Candlestick
            locale="en"
            enable_publishing={false}
            hide_side_toolbar={false}
            allow_symbol_change={true}
            details={true}
            hotlist={true}
            calendar={true}
        />
      </GlassCard>
    </div>
  );
};

export default Charting;
