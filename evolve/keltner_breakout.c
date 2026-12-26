#include <stdint.h>

static inline int32_t keltner_breakout(int32_t close, int32_t ema, int32_t atr, int32_t mult) {
    int32_t upper = ema + atr * mult;
    int32_t lower = ema - atr * mult;
    if (close > upper) return 1;
    if (close < lower) return -1;
    return 0;
}
/* paper only: Keltner channel breakout indicator */
double keltner_breakout(double price, double ema, double atr) {
    if (atr <= 0.0) return 0.0;
    double upper = ema + 2.0 * atr;
    double lower = ema - 2.0 * atr;
    if (price > upper) return 1.0;
    if (price < lower) return -1.0;
    return 0.0;
}
