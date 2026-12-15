#include <stdint.h>

static int adx_slope_filter(int16_t adx, int16_t prev_adx) {
    int16_t slope = adx - prev_adx;
    if (slope < 0) return 0;
    if (adx < 25) return 0;
    return 1;
}

int regime_detect(int16_t adx, int16_t prev_adx) {
    return adx_slope_filter(adx, prev_adx);
}
