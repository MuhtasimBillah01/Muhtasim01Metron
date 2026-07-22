import React, { useState, useEffect, useRef } from 'react';
import { Search, Loader2 } from 'lucide-react';
import axios from 'axios';

// A custom hook for debounce
function useDebounce(value, delay) {
  const [debouncedValue, setDebouncedValue] = useState(value);
  useEffect(() => {
    const handler = setTimeout(() => {
      setDebouncedValue(value);
    }, delay);
    return () => {
      clearTimeout(handler);
    };
  }, [value, delay]);
  return debouncedValue;
}

const SymbolAutocomplete = ({ value, onChange, marketType, exchange, tradingMode }) => {
  const [isOpen, setIsOpen] = useState(false);
  const [searchTerm, setSearchTerm] = useState(value);
  const [results, setResults] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const wrapperRef = useRef(null);

  const debouncedSearchTerm = useDebounce(searchTerm, 300);

  useEffect(() => {
    // Only fetch if we have a search term or if we want to show default options
    const fetchSymbols = async () => {
      setIsLoading(true);
      try {
        const res = await axios.get(`http://localhost:8000/api/market/symbols`, {
          params: {
            q: debouncedSearchTerm,
            market: marketType,
            exchange: exchange,
            mode: tradingMode
          }
        });
        setResults(res.data);
      } catch (error) {
        console.error("Error fetching symbols:", error);
        setResults([]);
      } finally {
        setIsLoading(false);
      }
    };

    if (isOpen) {
      fetchSymbols();
    }
  }, [debouncedSearchTerm, marketType, exchange, tradingMode, isOpen]);

  useEffect(() => {
    setSearchTerm(value);
  }, [value]);

  useEffect(() => {
    function handleClickOutside(event) {
      if (wrapperRef.current && !wrapperRef.current.contains(event.target)) {
        setIsOpen(false);
      }
    }
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  return (
    <div className="relative w-full" ref={wrapperRef}>
      <div className="relative">
        <input
          type="text"
          value={searchTerm}
          onChange={(e) => {
            setSearchTerm(e.target.value.toUpperCase());
            setIsOpen(true);
          }}
          onFocus={() => setIsOpen(true)}
          className="w-full bg-[#131722] border border-[#2B2B43] rounded-lg pl-10 pr-4 py-2.5 text-white focus:outline-none focus:border-[#2962ff] transition-colors"
          placeholder="Search Symbol (e.g. BTCUSDT)"
        />
        {isLoading ? (
          <Loader2 className="absolute left-3 top-3 w-4 h-4 text-gray-400 animate-spin" />
        ) : (
          <Search className="absolute left-3 top-3 w-4 h-4 text-gray-400" />
        )}
      </div>

      {isOpen && (
        <div className="absolute top-full left-0 right-0 mt-2 bg-[#181a25] border border-[#2B2B43] rounded-lg shadow-2xl z-50 overflow-hidden max-h-60 overflow-y-auto">
          {results.length > 0 ? (
            results.map((item) => (
              <div
                key={item.symbol}
                onClick={() => {
                  onChange(item.symbol);
                  setSearchTerm(item.symbol);
                  setIsOpen(false);
                }}
                className="flex flex-col px-4 py-2 hover:bg-[#2B2B43] cursor-pointer border-b border-[#2B2B43]/50 last:border-0 transition-colors"
              >
                <div className="flex justify-between items-center">
                  <span className="text-white font-bold text-sm tracking-wider">{item.symbol}</span>
                  <span className="text-xs font-semibold text-gray-500 bg-[#131722] px-2 py-0.5 rounded uppercase">{item.exchange}</span>
                </div>
                <span className="text-gray-400 text-xs mt-0.5">{item.name}</span>
              </div>
            ))
          ) : (
            <div className="px-4 py-3 text-sm text-gray-500 text-center">
              {isLoading ? 'Searching...' : 'No matching symbols found.'}
            </div>
          )}
        </div>
      )}
    </div>
  );
}

export default React.memo(SymbolAutocomplete);
