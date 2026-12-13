#include <stdint.h>

int64_t obv_filter(int64_t close, int64_t prev_close, int64_t volume, int64_t prev_obv) {
    int64_t obv = prev_obv;
    if (close > prev_close) obv += volume;
    else if (close < prev_close) obv -= volume;
    return obv;
}

int obv_pass(int64_t obv, int64_t threshold) {
    return obv > threshold;
}
