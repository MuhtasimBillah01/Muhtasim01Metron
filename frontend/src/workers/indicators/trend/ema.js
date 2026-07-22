import { indicatorRegistry } from '../../core/indicatorRegistry.js';
import { TypedMath } from '../../core/typedArrayMath.js';

class EMAIndicator {
    constructor(params = {}) {
        this.period = params.period || 14;
    }

    calculate(data) {
        if (!(data instanceof Float64Array)) {
            throw new Error("EMA requires Float64Array for memory efficiency");
        }
        return TypedMath.ema(data, this.period);
    }
}

class EMACrossIndicator {
    constructor(params = {}) {
        this.fastPeriod = params.fastPeriod || 9;
        this.slowPeriod = params.slowPeriod || 29;
        this.fastEma = new EMAIndicator({ period: this.fastPeriod });
        this.slowEma = new EMAIndicator({ period: this.slowPeriod });
    }

    calculate(data) {
        const fastLine = this.fastEma.calculate(data);
        const slowLine = this.slowEma.calculate(data);
        
        const length = data.length;
        const signals = TypedMath.createEmptyArray(length);
        signals.fill(0.0); // Default no signal
        
        if (length < 2) return signals;

        // O(N) vectorized cross logic
        for (let i = 1; i < length; i++) {
            const prevFast = fastLine[i - 1];
            const prevSlow = slowLine[i - 1];
            const currFast = fastLine[i];
            const currSlow = slowLine[i];

            if (prevFast <= prevSlow && currFast > currSlow) {
                signals[i] = 1.0; // Bullish cross
            } else if (prevFast >= prevSlow && currFast < currSlow) {
                signals[i] = -1.0; // Bearish cross
            }
        }

        return signals;
    }
}

indicatorRegistry.register('EMA', EMAIndicator);
indicatorRegistry.register('EMA_CROSS', EMACrossIndicator);
