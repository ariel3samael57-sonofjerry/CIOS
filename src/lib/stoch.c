/* paper-only stochastic oscillator for backtests */
#include <stdint.h>

static inline uint32_t stoch_k(uint32_t close, uint32_t low, uint32_t high) {
    if (high == low) return 50;
    uint32_t num = close - low;
    uint32_t den = high - low;
    return (100 * num) / den;
}

uint32_t stoch_osc(uint32_t *closes, uint32_t *highs, uint32_t *lows,
                   uint32_t len, uint32_t period) {
    if (len < period || period == 0) return 0;
    uint32_t hh = highs[len-1], ll = lows[len-1];
    for (uint32_t i = 1; i < period && i < len; i++) {
        if (highs[len-i] > hh) hh = highs[len-i];
        if (lows[len-i] < ll) ll = lows[len-i];
    }
    return stoch_k(closes[len-1], ll, hh);
}
