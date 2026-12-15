#include <stdint.h>

static inline uint32_t stoch_k(uint32_t close, uint32_t low, uint32_t high, uint32_t period) {
    if (high <= low || period == 0) return 0;
    uint32_t num = close - low;
    uint32_t den = high - low;
    return (uint32_t)((num * 10000ULL) / den);
}
