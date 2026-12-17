#include <stdint.h>
static inline int32_t keltner_breakout(int32_t price, int32_t ema, int32_t atr, int32_t mult) {
    int32_t upper = ema + atr * mult;
    int32_t lower = ema - atr * mult;
    if (price > upper) return 1;
    if (price < lower) return -1;
    return 0;
}
