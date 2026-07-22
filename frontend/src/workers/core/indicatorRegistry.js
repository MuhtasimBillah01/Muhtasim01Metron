/**
 * 1000% Modular Singleton Registry for Frontend Indicators.
 * Prevents large switch/case statements and ensures O(1) dynamic instantiation.
 */
class IndicatorRegistry {
    constructor() {
        if (!IndicatorRegistry.instance) {
            this.registry = new Map();
            IndicatorRegistry.instance = this;
        }
        return IndicatorRegistry.instance;
    }

    /**
     * Registers an indicator class.
     * @param {string} name - The unique identifier (e.g., 'SMA')
     * @param {class} indicatorClass - The class constructor
     */
    register(name, indicatorClass) {
        const upperName = name.toUpperCase();
        if (this.registry.has(upperName)) {
            console.warn(`[IndicatorRegistry] Warning: Indicator ${upperName} is being overwritten.`);
        }
        this.registry.set(upperName, indicatorClass);
    }

    /**
     * Retrieves an indicator instance.
     * @param {string} name - The indicator identifier
     * @param {object} params - Configuration params
     * @returns {object} An instance of the requested indicator
     */
    getIndicator(name, params = {}) {
        const upperName = name.toUpperCase();
        if (!this.registry.has(upperName)) {
            throw new Error(`[IndicatorRegistry] Indicator '${name}' not found. Please register it first.`);
        }
        const IndicatorClass = this.registry.get(upperName);
        return new IndicatorClass(params);
    }
}

// Export a single frozen instance to enforce Singleton pattern
export const indicatorRegistry = new IndicatorRegistry();
Object.freeze(indicatorRegistry);
