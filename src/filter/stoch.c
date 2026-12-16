#include <stdint.h>

static inline uint32_t stoch(uint32_t close, uint32_t low, uint32_t high, uint32_t period) {
    if (high == low) return 50;
    uint32_t k = 100 * (close - low) / (high - low);
    if (k > 100) k = 100;
    return k;
}

uint32_t paper_stoch_filter(uint32_t close, uint32_t low, uint32_t high) {
    return stoch(close, low, high, 14);
}
