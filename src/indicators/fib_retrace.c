#include <stdint.h>

/* paper-only fib retrace for signals; no mainnet, no keys */
double fib_retrace(double high, double low, uint8_t lvl) {
    double range = high - low;
    switch (lvl) {
    case 0: return high;
    case 1: return high - range * 0.236;
    case 2: return high - range * 0.382;
    case 3: return high - range * 0.5;
    case 4: return high - range * 0.618;
    case 5: return high - range * 0.786;
    case 6: return low;
    default: return high - range * 0.5;
    }
}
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
