#include <stdint.h>

int64_t obv_momentum_filter(int64_t prev_obv, int64_t close, int64_t prev_close, int64_t volume) {
    int64_t obv = prev_obv;
    if (close > prev_close) {
        obv += volume;
    } else if (close < prev_close) {
        obv -= volume;
    }
    int64_t momentum = obv - prev_obv;
    if (momentum > 0 && (close - prev_close) > 0) {
        return obv;
    }
    return prev_obv;
}
