#include <stdint.h>

static int64_t obv_prev_close;
static int64_t obv_accum;

int64_t obv_update(int64_t close, int64_t volume) {
    if (obv_prev_close == 0) {
        obv_prev_close = close;
        return 0;
    }
    if (close > obv_prev_close) obv_accum += volume;
    else if (close < obv_prev_close) obv_accum -= volume;
    obv_prev_close = close;
    return obv_accum;
}

int obv_trend(int64_t obv_val, int64_t prev_obv) {
    return (obv_val > prev_obv) ? 1 : (obv_val < prev_obv) ? -1 : 0;
}
