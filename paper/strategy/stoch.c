#include <stdint.h>

static inline uint32_t stoch(uint32_t close, uint32_t low, uint32_t high, uint32_t period) {
    if (period == 0) return 0;
    uint32_t hh = high;
    uint32_t ll = low;
    uint32_t range = hh > ll ? hh - ll : 1;
    uint32_t k = 100 * (close - ll) / range;
    return k > 100 ? 100 : k;
}
