import { indicatorRegistry } from '../../core/indicatorRegistry.js';
import { TypedMath } from '../../core/typedArrayMath.js';

class RSIIndicator {
    constructor(params = {}) {
        this.period = params.period || 14;
    }

    calculate(data) {
        if (!(data instanceof Float64Array)) {
            throw new Error("RSI requires Float64Array for memory efficiency");
        }

        const length = data.length;
        const out = TypedMath.createEmptyArray(length);
        if (length <= this.period) return out;

        let avgGain = 0;
        let avgLoss = 0;

        // First average gain/loss
        for (let i = 1; i <= this.period; i++) {
            const delta = data[i] - data[i - 1];
            if (delta > 0) {
                avgGain += delta;
            } else {
                avgLoss += Math.abs(delta);
            }
        }

        avgGain /= this.period;
        avgLoss /= this.period;

        if (avgLoss === 0) {
            out[this.period] = 100.0;
        } else {
            const rs = avgGain / avgLoss;
            out[this.period] = 100.0 - (100.0 / (1.0 + rs));
        }

        // Wilder's smoothing
        for (let i = this.period + 1; i < length; i++) {
            const delta = data[i] - data[i - 1];
            let gain = 0;
            let loss = 0;

            if (delta > 0) {
                gain = delta;
            } else {
                loss = Math.abs(delta);
            }

            avgGain = (avgGain * (this.period - 1) + gain) / this.period;
            avgLoss = (avgLoss * (this.period - 1) + loss) / this.period;

            if (avgLoss === 0) {
                out[i] = 100.0;
            } else {
                const rs = avgGain / avgLoss;
                out[i] = 100.0 - (100.0 / (1.0 + rs));
            }
        }

        return out;
    }
}

indicatorRegistry.register('RSI', RSIIndicator);
