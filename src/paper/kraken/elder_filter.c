#include <stdint.h>

int32_t elder_impulse(int32_t close, int32_t ema13, int32_t macd_hist) {
    int32_t bull = (close > ema13) && (macd_hist > 0);
    int32_t bear = (close < ema13) && (macd_hist < 0);
    if (bull) return 1;
    if (bear) return -1;
    return 0;
}
