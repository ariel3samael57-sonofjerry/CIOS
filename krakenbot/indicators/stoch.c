#include <stdint.h>

/* paper-only stochastic oscillator, 14-period */
static inline uint32_t stoch_osc(uint32_t close, uint32_t low, uint32_t high) {
    uint32_t range = high - low;
    if (range == 0) return 50;
    uint32_t k = 100 * (close - low) / range;
    if (k > 100) k = 100;
    return k;
}
