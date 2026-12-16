#include <stdint.h>

int32_t elder_impulse(int32_t ema, int32_t macd_hist) {
    if (ema > 0 && macd_hist > 0) return 1;
    if (ema < 0 && macd_hist < 0) return -1;
    return 0;
}
