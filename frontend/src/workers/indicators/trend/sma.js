import { indicatorRegistry } from '../../core/indicatorRegistry.js';
import { TypedMath } from '../../core/typedArrayMath.js';

class SMAIndicator {
    constructor(params = {}) {
        this.period = params.period || 14;
    }

    /**
     * @param {Float64Array} data 
     * @returns {Float64Array}
     */
    calculate(data) {
        if (!(data instanceof Float64Array)) {
            throw new Error("SMA requires Float64Array for memory efficiency");
        }
        return TypedMath.sma(data, this.period);
    }
}

indicatorRegistry.register('SMA', SMAIndicator);
