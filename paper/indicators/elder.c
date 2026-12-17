#include <stdint.h>

int elder_impulse(int ema_slope, int macd_hist) {
    if (ema_slope > 0 && macd_hist > 0) return 1;
    if (ema_slope < 0 && macd_hist < 0) return -1;
    return 0;
}
