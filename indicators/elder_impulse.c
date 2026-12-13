#include <stdint.h>

int32_t elder_impulse(int ema_rising, int macd_rising) {
    if (ema_rising && macd_rising) return 1;
    if (!ema_rising && !macd_rising) return -1;
    return 0;
}
