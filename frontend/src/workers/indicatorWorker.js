/**
 * Main Web Worker for Indicator Calculations (Layer 17 Engine).
 * Runs on a background thread to keep React UI at 60 FPS.
 * Uses Transferable Objects for Zero-Copy Data Passing.
 */

import { indicatorRegistry } from './core/indicatorRegistry.js';
// Auto-initialize indicators here
import './indicators/index.js';

self.onmessage = function(e) {
    const { id, type, indicatorName, params, dataBuffer } = e.data;

    try {
        if (type === 'CALCULATE') {
            // 1. Reconstruct Float64Array from the raw ArrayBuffer without copying
            const inputData = new Float64Array(dataBuffer);
            
            // 2. Get the dynamically registered indicator (No if/else chains!)
            const indicator = indicatorRegistry.getIndicator(indicatorName, params);
            
            // 3. Perform the mathematical calculation
            // Result MUST be a Float64Array
            const resultData = indicator.calculate(inputData);
            
            // 4. Transfer the buffer back to the main thread with Zero-Copy
            // The array 'resultData.buffer' is detached from the worker context
            // ensuring O(1) memory transfer overhead.
            self.postMessage({
                id: id,
                status: 'SUCCESS',
                resultBuffer: resultData.buffer
            }, [resultData.buffer]);
        }
        else if (type === 'PING') {
            self.postMessage({ status: 'PONG' });
        }
        else {
            console.error('[IndicatorWorker] Unknown event type:', type);
        }
    } catch (error) {
        self.postMessage({
            id: id,
            status: 'ERROR',
            errorMessage: error.message
        });
    }
};
