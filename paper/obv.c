#include <stdint.h>

static int64_t obv_update(int64_t prev_obv, int64_t close, int64_t prev_close, uint64_t volume) {
    if (close > prev_close) return prev_obv + (int64_t)volume;
    if (close < prev_close) return prev_obv - (int64_t)volume;
    return prev_obv;
}

static int obv_divergence(int64_t price_slope, int64_t obv_slope) {
    if (price_slope > 0 && obv_slope < 0) return 1;
    if (price_slope < 0 && obv_slope > 0) return -1;
    return 0;
}
