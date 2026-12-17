#include <stdint.h>

static inline uint32_t stoch(uint32_t close, uint32_t low, uint32_t high, uint32_t period) {
    if (high == low || period == 0) return 50;
    uint32_t k = 100 * (close - low) / (high - low);
    return k > 100 ? 100 : k;
}

uint32_t fitness_stochastic(uint32_t *closes, uint32_t *lows, uint32_t *highs, uint32_t len) {
    if (len < 14) return 0;
    uint32_t sum = 0;
    for (uint32_t i = 14; i < len; i++) {
        uint32_t ll = lows[i-14];
        uint32_t hh = highs[i-14];
        for (uint32_t j = i-13; j <= i; j++) { if (lows[j] < ll) ll = lows[j]; if (highs[j] > hh) hh = highs[j]; }
        sum += stoch(closes[i], ll, hh, 14);
    }
    return sum / (len - 14);
}
