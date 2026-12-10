#include <stdint.h>

static inline uint32_t fib_retrace(uint32_t high, uint32_t low, uint8_t level) {
    uint32_t diff = high - low;
    if (level == 0) return high;
    if (level == 1) return high - (diff * 236) / 1000;
    if (level == 2) return high - (diff * 382) / 1000;
    if (level == 3) return high - (diff * 500) / 1000;
    if (level == 4) return high - (diff * 618) / 1000;
    return low;
}
