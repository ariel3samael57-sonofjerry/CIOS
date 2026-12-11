#include <stdint.h>

static inline int keltner_breakout(uint64_t close, uint64_t ema, uint64_t atr, uint64_t mult) {
    uint64_t upper = ema + (atr * mult);
    uint64_t lower = ema - (atr * mult);
    if (close > upper) return 1;
    if (close < lower) return -1;
    return 0;
}
