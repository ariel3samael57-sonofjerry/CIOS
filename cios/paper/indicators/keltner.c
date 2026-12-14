#include <stdint.h>
static inline int keltner_breakout(uint64_t close, uint64_t upper, uint64_t lower) {
    if (close > upper) return 1;
    if (close < lower) return -1;
    return 0;
}
