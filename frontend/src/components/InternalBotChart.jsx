import React, { useEffect, useRef, useState } from 'react';
import { createChart, ColorType, CandlestickSeries } from 'lightweight-charts';
import { useChartEngine } from '../hooks/useChartEngine';
import { useIndicatorEngine } from '../hooks/useIndicatorEngine';
import { Loader2, ChevronDown, Activity, X } from 'lucide-react';

const TIMEFRAMES = ['1m', '3m', '5m', '15m', '30m', '1h', '4h', '6h', '1d'];

/**
 * InternalBotChart
 * Architecture Layer 1: ChartRenderer
 * 1000% Modular, Memory Leak proof lightweight-chart component.
 */
export default function InternalBotChart({ symbol = 'BTCUSDT', marketType = 'crypto', indicatorConfig, setIndicatorConfig }) {
  const chartContainerRef = useRef(null);
  const [timeframe, setTimeframe] = useState('1m');
  const [chartInstance, setChartInstance] = useState(null);
  
  // UI States
  const [showTimeframeMenu, setShowTimeframeMenu] = useState(false);

  // Market Session Toggle (Forex: Asian, London, NY) vs (Crypto: 24/7 continuous)
  const [sessionEnabled, setSessionEnabled] = useState(false);

  // Break the circular dependency between hooks using a ref for callbacks
  const engineCallbacksRef = useRef({ initWorkerData: null, sendTickToWorker: null });

  // Hook handles WS + API bridging (Layer 2 & 4)
  const { initialData, loading, chartSeriesRef } = useChartEngine(
    symbol, 
    marketType,
    timeframe,
    (initData) => engineCallbacksRef.current.initWorkerData?.(initData),
    (tick) => engineCallbacksRef.current.sendTickToWorker?.(tick)
  );

  // Hook handles Web Worker Indicators (Layer 3)
  const { 
    updateConfig, 
    toggleIndicator, 
    initWorkerData, 
    sendTickToWorker 
  } = useIndicatorEngine(chartInstance, { mainSeries: chartSeriesRef?.current }, indicatorConfig, setIndicatorConfig);

  // Assign latest callbacks to ref
  engineCallbacksRef.current.initWorkerData = initWorkerData;
  engineCallbacksRef.current.sendTickToWorker = sendTickToWorker;

  useEffect(() => {
    if (loading || !chartContainerRef.current) return;

    // Layer 1 Memory Leak Prevention: Canvas Resize Observer
    const handleResize = () => {
      if (chartContainerRef.current && chart) {
        chart.applyOptions({ 
          width: chartContainerRef.current.clientWidth,
          height: chartContainerRef.current.clientHeight
        });
      }
    };

    const chart = createChart(chartContainerRef.current, {
      layout: {
        background: { type: ColorType.Solid, color: '#131722' }, // Ultra Premium Dark Mode
        textColor: '#C3C6D4',
      },
      grid: {
        vertLines: { color: '#2B2B43' },
        horzLines: { color: '#2B2B43' },
      },
      width: chartContainerRef.current.clientWidth,
      height: chartContainerRef.current.clientHeight || 450,
      crosshair: {
        mode: 1, // Magnet Mode
      },
      timeScale: {
        timeVisible: true,
        secondsVisible: false,
        borderColor: '#2B2B43',
        rightOffset: 10,
        barSpacing: 8,
      },
      rightPriceScale: {
        visible: true,
        borderVisible: false,
        autoScale: true,
      },
    });

    // Determine price precision based on market type and symbol
    let precision = 2;
    if (marketType === 'forex') {
      precision = symbol.toUpperCase().includes('JPY') ? 3 : 5;
    } else if (initialData && initialData.length > 0) {
      const price = initialData[0].close;
      if (price < 0.001) precision = 6;
      else if (price < 1) precision = 4;
    }
    
    const minMove = 1 / Math.pow(10, precision);

    const candlestickSeries = chart.addSeries(CandlestickSeries, {
      upColor: '#26a69a',
      downColor: '#ef5350',
      borderVisible: false,
      wickUpColor: '#26a69a',
      wickDownColor: '#ef5350',
      priceFormat: {
        type: 'price',
        precision: precision,
        minMove: minMove,
      },
    });

    // Populate Initial Candles
    candlestickSeries.setData(initialData);
    
    // Pass the series reference
    chartSeriesRef.current = candlestickSeries;
    
    // Save chart instance to state for Indicator Engine to attach LineSeries
    setChartInstance(chart);

    const resizeObserver = new ResizeObserver(handleResize);
    resizeObserver.observe(chartContainerRef.current);

    return () => {
      // Layer 1 Cleanup: Canvas Garbage Collection
      resizeObserver.disconnect();
      chart.remove(); 
      setChartInstance(null);
    };
  }, [loading, initialData]); // Dependencies strictly controlled to prevent re-renders

  return (
    <div className="flex flex-col w-full h-full bg-[#131722] rounded-xl shadow-2xl overflow-hidden border border-[#2B2B43] relative">
      {/* Top Toolbar */}
      <div className="flex items-center justify-between p-3 border-b border-[#2B2B43] bg-[#181a25]">
        
        {/* Timeframes & Indicators (TradingView Style) */}
        <div className="flex items-center space-x-3 z-30">
          
          {/* Timeframe Dropdown */}
          <div className="relative">
            <button
              onClick={() => setShowTimeframeMenu(!showTimeframeMenu)}
              className="flex items-center space-x-1 px-3 py-1.5 text-xs font-semibold rounded-md bg-[#2B2B43] text-white hover:bg-[#3b3b5c] transition-colors"
            >
              <span>{timeframe}</span>
              <ChevronDown className="w-3 h-3 text-gray-400" />
            </button>
            
            {showTimeframeMenu && (
              <div className="absolute top-full left-0 mt-2 w-32 bg-[#181a25] border border-[#2B2B43] rounded-lg shadow-xl py-2 grid grid-cols-3 gap-1 p-2">
                {TIMEFRAMES.map((tf) => (
                  <button
                    key={tf}
                    onClick={() => {
                      setTimeframe(tf);
                      setShowTimeframeMenu(false);
                    }}
                    className={`px-2 py-1 text-xs font-semibold rounded text-center transition-colors ${
                      timeframe === tf 
                        ? 'bg-[#2962ff] text-white' 
                        : 'text-gray-400 hover:bg-[#2B2B43] hover:text-white'
                    }`}
                  >
                    {tf}
                  </button>
                ))}
              </div>
            )}
          </div>
        </div>

          {/* Timeframe Dropdown */}
        <div className="flex items-center space-x-6 z-20">
          
          {/* Market Session Toggle */}
          <label className="flex items-center space-x-2 cursor-pointer group">
            <span className="text-xs font-medium text-gray-400 group-hover:text-white transition-colors">
              {marketType === 'forex' ? 'Killzones (NY/LDN)' : '24/7 Flow (Crypto)'}
            </span>
            <div className="relative flex items-center">
              <input 
                type="checkbox" 
                className="sr-only" 
                checked={sessionEnabled}
                onChange={(e) => setSessionEnabled(e.target.checked)}
              />
              <div className={`block w-10 h-5 rounded-full transition-colors ${sessionEnabled ? 'bg-[#2962ff]' : 'bg-[#2B2B43]'}`}></div>
              <div className={`absolute left-0.5 top-0.5 bg-white w-4 h-4 rounded-full transition-transform duration-300 shadow-sm ${sessionEnabled ? 'transform translate-x-5' : ''}`}></div>
            </div>
          </label>
          
          {/* Symbol */}
          <div className="flex items-center space-x-2 bg-[#2B2B43] px-4 py-1 rounded-lg">
            <span className={`w-2 h-2 rounded-full ${loading ? 'bg-yellow-400 animate-pulse' : 'bg-green-500 shadow-[0_0_8px_#22c55e]'}`}></span>
            <span className="text-white font-bold text-sm tracking-wider">{symbol}</span>
          </div>
        </div>
      </div>

      {/* Chart Canvas Area */}
      <div className="relative flex-1 min-h-[450px]">
        {loading && (
          <div className="absolute inset-0 flex flex-col items-center justify-center bg-[#131722]/80 backdrop-blur-sm z-30 transition-opacity">
            <Loader2 className="w-10 h-10 text-[#2962ff] animate-spin mb-4 drop-shadow-[0_0_10px_rgba(41,98,255,0.5)]" />
            <span className="text-white font-medium tracking-wide">Syncing Data Store...</span>
            <span className="text-gray-400 text-xs mt-1">Fetching latest 1000 candles</span>
          </div>
        )}
        
        <div ref={chartContainerRef} className="absolute inset-0 w-full h-full z-10" />
      </div>
    </div>
  );
}
