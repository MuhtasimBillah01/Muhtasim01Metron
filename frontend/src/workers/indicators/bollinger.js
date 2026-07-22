export function calculateBollingerBands(data, period, stdDevMultiplier) {
    if (!data || data.length < period) return { upper: [], middle: [], lower: [] };
    
    const upper = [];
    const middle = [];
    const lower = [];
    
    for (let i = 0; i < period - 1; i++) {
        upper.push({ time: data[i].time, value: null });
        middle.push({ time: data[i].time, value: null });
        lower.push({ time: data[i].time, value: null });
    }
    
    for (let i = period - 1; i < data.length; i++) {
        // Calculate SMA
        let sum = 0;
        for (let j = 0; j < period; j++) {
            sum += data[i - j].close;
        }
        const sma = sum / period;
        
        // Calculate Standard Deviation
        let varianceSum = 0;
        for (let j = 0; j < period; j++) {
            varianceSum += Math.pow(data[i - j].close - sma, 2);
        }
        const stdDev = Math.sqrt(varianceSum / period);
        
        const upperBand = sma + (stdDev * stdDevMultiplier);
        const lowerBand = sma - (stdDev * stdDevMultiplier);
        
        upper.push({ time: data[i].time, value: upperBand });
        middle.push({ time: data[i].time, value: sma });
        lower.push({ time: data[i].time, value: lowerBand });
    }
    
    return { upper, middle, lower };
}
