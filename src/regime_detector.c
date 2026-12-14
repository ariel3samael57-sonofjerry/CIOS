#include <stdint.h>

int regime_detect(double ema_fast, double ema_slow, double adx_slope) {
    if (ema_fast > ema_slow && adx_slope > 0.0) return 1;
    if (ema_fast < ema_slow && adx_slope < 0.0) return -1;
    return 0;
}
