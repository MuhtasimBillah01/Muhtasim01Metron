export function calculateSMC(data, volumeThreshold = 1.5, lookback = 20) {
    if (!data || data.length < lookback) return [];

    const orderBlocks = [];
    
    // Calculate average volume for the lookback period
    for (let i = lookback; i < data.length; i++) {
        let volSum = 0;
        for (let j = 1; j <= lookback; j++) {
            // If backend doesn't provide volume, default to 1 to avoid NaN
            volSum += (data[i - j].volume || 1); 
        }
        const avgVol = volSum / lookback;
        const currentVol = data[i].volume || 1;
        
        // Impulse move check (Large spread + High volume)
        const spread = Math.abs(data[i].close - data[i].open);
        const atrSum = data.slice(i - lookback, i).reduce((acc, curr) => acc + Math.abs(curr.high - curr.low), 0);
        const atr = atrSum / lookback;
        
        const isImpulse = spread > atr * 1.5 && currentVol > avgVol * volumeThreshold;
        
        if (isImpulse) {
            const isBullish = data[i].close > data[i].open;
            
            // Find the last opposite candle before this impulse
            let obCandle = null;
            for (let k = i - 1; k >= Math.max(0, i - 10); k--) {
                const prevBullish = data[k].close > data[k].open;
                if (isBullish && !prevBullish) {
                    obCandle = data[k];
                    break;
                }
                if (!isBullish && prevBullish) {
                    obCandle = data[k];
                    break;
                }
            }
            
            if (obCandle) {
                orderBlocks.push({
                    time: obCandle.time,
                    type: isBullish ? 'Bullish OB' : 'Bearish OB',
                    high: obCandle.high,
                    low: obCandle.low,
                    color: isBullish ? 'rgba(16, 185, 129, 0.2)' : 'rgba(239, 68, 68, 0.2)' // Tailwind Emerald/Red
                });
            }
        }
    }
    
    return orderBlocks;
}
