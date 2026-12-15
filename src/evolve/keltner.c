#include <stdint.h>
static inline int32_t keltner_filter(int32_t ema, int32_t atr, int32_t mult) {
    int32_t upper = ema + atr * mult;
    int32_t lower = ema - atr * mult;
    if (ema > upper) return upper;
    if (ema < lower) return lower;
    return ema;
}
