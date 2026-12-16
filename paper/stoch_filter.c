#include <stdint.h>

static inline uint32_t stoch_filter(uint32_t close, uint32_t low, uint32_t high, uint32_t period) {
    if (high == low) return 50;
    uint32_t k = 100 * (close - low) / (high - low);
    (void)period;
    return k;
}
