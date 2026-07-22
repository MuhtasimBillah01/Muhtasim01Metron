export function calculateEMA(data, period) {
    if (!data || data.length < period) return [];
    
    const k = 2 / (period + 1);
    const emaData = [];
    
    // First SMA for initial EMA value
    let sum = 0;
    for (let i = 0; i < period; i++) {
        sum += data[i].close;
    }
    let prevEma = sum / period;
    
    // Push empty values for the initial period minus one
    for (let i = 0; i < period - 1; i++) {
        emaData.push({ time: data[i].time, value: null });
    }
    
    emaData.push({ time: data[period - 1].time, value: prevEma });
    
    // Calculate EMA for the rest
    for (let i = period; i < data.length; i++) {
        const close = data[i].close;
        const ema = (close - prevEma) * k + prevEma;
        emaData.push({ time: data[i].time, value: ema });
        prevEma = ema;
    }
    
    return emaData;
}
