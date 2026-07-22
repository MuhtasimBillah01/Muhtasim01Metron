import { useState, useEffect, useRef } from 'react';
import { LineSeries } from 'lightweight-charts';

/**
 * useIndicatorEngine Hook
 * Acts as the bridge between React Main Thread and the Web Worker.
 * Handles Worker lifecycle, Configuration State, and LineSeries rendering.
 */
export function useIndicatorEngine(chartInstance, seriesConfig, config, setConfig) {
    const workerRef = useRef(null);

    const seriesRefs = useRef({});

    useEffect(() => {
        if (!chartInstance) return;

        // Initialize Web Worker as an ES Module (required for imports inside worker)
        workerRef.current = new Worker(new URL('../workers/indicatorWorker.js', import.meta.url), { type: 'module' });

        // Listen for results from Worker
        workerRef.current.onmessage = (e) => {
            if (e.data.type === 'INDICATOR_RESULTS') {
                const results = e.data.payload;
                renderIndicators(results);
            }
        };

        return () => {
            if (workerRef.current) {
                workerRef.current.terminate();
            }
        };
    }, [chartInstance]);

    // Send updated config to worker whenever user changes settings
    useEffect(() => {
        if (workerRef.current) {
            workerRef.current.postMessage({
                type: 'CONFIG_CHANGE',
                payload: { config }
            });
        }
    }, [config]);

    const initWorkerData = (data) => {
        if (workerRef.current) {
            workerRef.current.postMessage({
                type: 'INIT_DATA',
                payload: { data, config }
            });
        }
    };

    const sendTickToWorker = (tick) => {
        if (workerRef.current) {
            workerRef.current.postMessage({
                type: 'TICK_UPDATE',
                payload: { tick }
            });
        }
    };

    const updateConfig = (key, value) => {
        if(setConfig) {
            setConfig(prev => ({
                ...prev,
                [key]: { ...prev[key], ...value }
            }));
        }
    };

    const toggleIndicator = (key) => {
        if(setConfig) {
            setConfig(prev => ({
                ...prev,
                [key]: { ...prev[key], enabled: !prev[key].enabled }
            }));
        }
    };

    // Lightweight Charts Rendering Logic
    const renderIndicators = (results) => {
        if (!chartInstance) return;

        // --- EMA Rendering ---
        if (results.emaFast && config.ema.enabled) {
            if (!seriesRefs.current.emaFast) {
                seriesRefs.current.emaFast = chartInstance.addSeries(LineSeries, { color: '#2962FF', lineWidth: 2 });
            }
            // Filter out nulls
            seriesRefs.current.emaFast.setData(results.emaFast.filter(d => d.value !== null));
        } else if (seriesRefs.current.emaFast && !config.ema.enabled) {
            chartInstance.removeSeries(seriesRefs.current.emaFast);
            delete seriesRefs.current.emaFast;
        }

        if (results.emaSlow && config.ema.enabled) {
            if (!seriesRefs.current.emaSlow) {
                seriesRefs.current.emaSlow = chartInstance.addSeries(LineSeries, { color: '#FF6D00', lineWidth: 2 });
            }
            seriesRefs.current.emaSlow.setData(results.emaSlow.filter(d => d.value !== null));
        } else if (seriesRefs.current.emaSlow && !config.ema.enabled) {
            chartInstance.removeSeries(seriesRefs.current.emaSlow);
            delete seriesRefs.current.emaSlow;
        }

        // --- Bollinger Bands Rendering ---
        if (results.bollinger && config.bollinger.enabled) {
            if (!seriesRefs.current.bbUpper) {
                seriesRefs.current.bbUpper = chartInstance.addSeries(LineSeries, { color: 'rgba(255, 255, 255, 0.5)', lineWidth: 1, lineStyle: 2 });
                seriesRefs.current.bbLower = chartInstance.addSeries(LineSeries, { color: 'rgba(255, 255, 255, 0.5)', lineWidth: 1, lineStyle: 2 });
                seriesRefs.current.bbMiddle = chartInstance.addSeries(LineSeries, { color: 'rgba(255, 255, 255, 0.8)', lineWidth: 1 });
            }
            seriesRefs.current.bbUpper.setData(results.bollinger.upper.filter(d => d.value !== null));
            seriesRefs.current.bbLower.setData(results.bollinger.lower.filter(d => d.value !== null));
            seriesRefs.current.bbMiddle.setData(results.bollinger.middle.filter(d => d.value !== null));
        } else if (seriesRefs.current.bbUpper && !config.bollinger.enabled) {
            chartInstance.removeSeries(seriesRefs.current.bbUpper);
            chartInstance.removeSeries(seriesRefs.current.bbLower);
            chartInstance.removeSeries(seriesRefs.current.bbMiddle);
            delete seriesRefs.current.bbUpper;
            delete seriesRefs.current.bbLower;
            delete seriesRefs.current.bbMiddle;
        }

        // --- SMC Rendering (Markers on main candlestick series) ---
        // SMC requires markers to be placed on the main Candlestick series,
        // which means useChartEngine or InternalBotChart must expose a way to setMarkers.
        // For architectural decoupling, if SMC is enabled, we invoke a callback or return it.
        // Actually, we can return the SMC markers so InternalBotChart can apply them to the candlestick series.
        if (seriesConfig && seriesConfig.mainSeries) {
            if (results.smc && config.smc.enabled) {
                const markers = results.smc.map(ob => ({
                    time: ob.time,
                    position: ob.type === 'Bullish OB' ? 'belowBar' : 'aboveBar',
                    color: ob.type === 'Bullish OB' ? '#10B981' : '#EF4444',
                    shape: ob.type === 'Bullish OB' ? 'arrowUp' : 'arrowDown',
                    text: ob.type
                }));
                seriesConfig.mainSeries.setMarkers(markers);
            } else {
                seriesConfig.mainSeries.setMarkers([]);
            }
        }
    };

    return { config, updateConfig, toggleIndicator, initWorkerData, sendTickToWorker };
}
