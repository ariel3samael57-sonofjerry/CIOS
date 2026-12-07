#include <stdint.h>
static inline uint32_t stoch(uint32_t close, uint32_t low, uint32_t high) {
    if (high == low) return 50;
    uint32_t k = 100 * (close - low) / (high - low);
    return k > 100 ? 100 : k;
}
