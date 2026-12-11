#include <stdint.h>

/* paper krakenbot fitness: stochastic oscillator */
static inline uint32_t stoch_osc(uint32_t close, uint32_t low, uint32_t high, uint32_t period) {
    if (high == low || period == 0) return 50;
    uint32_t k = 100 * (close - low) / (high - low);
    if (k > 100) k = 100;
    return k;
}

uint32_t fitness_stoch(uint32_t *closes, uint32_t *lows, uint32_t *highs, uint32_t n) {
    if (n < 14) return 0;
    uint32_t sum = 0;
    for (uint32_t i = n - 14; i < n; i++) {
        sum += stoch_osc(closes[i], lows[i], highs[i], 14);
    }
    return sum / 14;
}
