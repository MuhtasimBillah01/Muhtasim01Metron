import React, { useState, useEffect, useRef } from 'react';
import { useAssetStore } from '../store/useAssetStore';
import { Search, Loader2, TrendingUp, DollarSign, Activity, Bitcoin } from 'lucide-react';

export function UniversalSymbolSelector({ 
  value = 'BTC/USDT', 
  marketType = 'crypto',
  exchange = 'binance',
  tradingMode = 'spot',
  onChange 
}) {
  const [isOpen, setIsOpen] = useState(false);
  const [search, setSearch] = useState('');
  const wrapperRef = useRef(null);
  
  const { symbols, loading, fetchSymbols } = useAssetStore();
  
  // Close dropdown on outside click
  useEffect(() => {
    function handleClickOutside(event) {
      if (wrapperRef.current && !wrapperRef.current.contains(event.target)) {
        setIsOpen(false);
      }
    }
    document.addEventListener("mousedown", handleClickOutside);
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, [wrapperRef]);
  
  // Fetch symbols on mount and when filters change
  useEffect(() => {
    fetchSymbols('', exchange, marketType);
  }, [exchange, marketType]);
  
  // Debounce search
  useEffect(() => {
    const timeoutId = setTimeout(() => {
      fetchSymbols(search, exchange, marketType);
    }, 300);
    return () => clearTimeout(timeoutId);
  }, [search, exchange, marketType]);

  const handleSelect = (sym) => {
    // Return to parent: symbol string, market_type, exchange, mode
    onChange(sym.symbol, sym.market_type, sym.exchange, sym.mode);
    setSearch('');
    setIsOpen(false);
  };
  
  const getIcon = (type) => {
    switch(type) {
      case 'crypto': return <Bitcoin className="w-4 h-4 text-orange-400" />;
      case 'forex': return <DollarSign className="w-4 h-4 text-green-400" />;
      case 'commodity': return <TrendingUp className="w-4 h-4 text-yellow-400" />;
      case 'stock': return <Activity className="w-4 h-4 text-blue-400" />;
      default: return <Activity className="w-4 h-4 text-gray-400" />;
    }
  };

  return (
    <div ref={wrapperRef} className="relative w-full z-50">
      <div 
        onClick={() => setIsOpen(!isOpen)}
        className="w-full bg-[#131722] border border-[#2B2B43] rounded-lg px-4 py-2.5 text-white flex items-center justify-between cursor-pointer hover:border-[#2962ff] transition-colors"
      >
        <span className="font-bold tracking-wider">{value}</span>
        <Search className="w-4 h-4 text-gray-400" />
      </div>
      
      {isOpen && (
        <div className="absolute top-full left-0 mt-2 w-full bg-[#181a25] border border-[#2B2B43] rounded-lg shadow-2xl overflow-hidden z-50">
          <div className="p-3 border-b border-[#2B2B43] bg-[#131722]">
            <div className="relative">
              <Search className="absolute left-3 top-2.5 w-4 h-4 text-gray-400" />
              <input
                type="text"
                autoFocus
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                placeholder="Search unified asset (e.g., BTC, GOLD, EUR)..."
                className="w-full bg-[#1e2230] border border-[#2B2B43] rounded-md pl-9 pr-4 py-2 text-sm text-white focus:outline-none focus:border-[#2962ff] transition-colors"
              />
            </div>
          </div>
          
          <div className="max-h-64 overflow-y-auto custom-scrollbar p-2">
            {loading ? (
              <div className="flex flex-col items-center justify-center py-6 text-gray-400">
                <Loader2 className="w-6 h-6 animate-spin mb-2 text-[#2962ff]" />
                <span className="text-sm">Fetching markets...</span>
              </div>
            ) : symbols.length > 0 ? (
              <div className="space-y-1">
                {symbols.map((sym, idx) => (
                  <div
                    key={idx}
                    onClick={() => handleSelect(sym)}
                    className="flex items-center justify-between px-3 py-2 rounded-md hover:bg-[#2B2B43] cursor-pointer group transition-colors"
                  >
                    <div className="flex items-center space-x-3">
                      {getIcon(sym.market_type)}
                      <div>
                        <div className="text-white font-bold text-sm group-hover:text-[#2962ff] transition-colors">
                          {sym.symbol}
                        </div>
                        <div className="text-xs text-gray-400">
                          {sym.name} • {sym.exchange.toUpperCase()}
                        </div>
                      </div>
                    </div>
                    <div className="flex flex-col items-end">
                      <span className="text-[10px] uppercase tracking-wider font-semibold text-gray-500 bg-[#131722] px-2 py-0.5 rounded">
                        {sym.mode}
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <div className="text-center py-6 text-gray-500 text-sm">
                No matching assets found
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
