/**
 * Zero-Copy Math Utilities for Float64Array
 * Ensures the JS Engine does not fallback to dynamic arrays or trigger GC pauses.
 */

export const TypedMath = {
    /**
     * Creates a pre-allocated Float64Array filled with NaNs
     * @param {number} length 
     * @returns {Float64Array}
     */
    createEmptyArray(length) {
        const arr = new Float64Array(length);
        arr.fill(NaN);
        return arr;
    },

    /**
     * Calculates the Simple Moving Average over a Float64Array in O(N) time.
     * @param {Float64Array} data 
     * @param {number} period 
     * @returns {Float64Array}
     */
    sma(data, period) {
        const length = data.length;
        const out = this.createEmptyArray(length);
        if (length < period) return out;

        let sum = 0;
        // Initial sum
        for (let i = 0; i < period; i++) {
            sum += data[i];
        }
        out[period - 1] = sum / period;

        // Rolling sum for O(N) performance
        for (let i = period; i < length; i++) {
            sum = sum + data[i] - data[i - period];
            out[i] = sum / period;
        }

        return out;
    },

    /**
     * Calculates Exponential Moving Average over a Float64Array
     * @param {Float64Array} data 
     * @param {number} period 
     * @returns {Float64Array}
     */
    ema(data, period) {
        const length = data.length;
        const out = this.createEmptyArray(length);
        if (length < period) return out;

        const multiplier = 2.0 / (period + 1.0);
        
        let sum = 0;
        for (let i = 0; i < period; i++) {
            sum += data[i];
        }
        out[period - 1] = sum / period;

        for (let i = period; i < length; i++) {
            if (Number.isNaN(data[i])) {
                out[i] = out[i-1]; // Carry forward
            } else {
                out[i] = (data[i] - out[i - 1]) * multiplier + out[i - 1];
            }
        }
        
        return out;
    }
};
