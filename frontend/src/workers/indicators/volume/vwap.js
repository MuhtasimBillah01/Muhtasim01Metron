import { indicatorRegistry } from '../../core/indicatorRegistry.js';
import { TypedMath } from '../../core/typedArrayMath.js';

class VWAPIndicator {
    constructor(params = {}) {
        // Expected flattened OHLCV format [O, H, L, C, V] per candle
        this.stride = 5; 
    }

    /**
     * @param {Float64Array} data - Flattened OHLCV array
     */
    calculate(data) {
        if (!(data instanceof Float64Array)) {
            throw new Error("VWAP requires Float64Array for memory efficiency");
        }

        const length = data.length / this.stride;
        const out = TypedMath.createEmptyArray(length);
        
        let cumPv = 0;
        let cumVol = 0;

        // O(1) step cumulative sum
        for (let i = 0; i < length; i++) {
            const offset = i * this.stride;
            const high = data[offset + 1];
            const low = data[offset + 2];
            const close = data[offset + 3];
            const volume = data[offset + 4];

            const typicalPrice = (high + low + close) / 3.0;
            
            cumPv += typicalPrice * volume;
            cumVol += volume;

            if (cumVol > 0) {
                out[i] = cumPv / cumVol;
            }
        }

        return out;
    }
}

indicatorRegistry.register('VWAP', VWAPIndicator);
