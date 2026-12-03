#include <stdint.h>

int64_t obv_filter(int64_t vol, int64_t close, int64_t prev_close, int64_t prev_obv) {
    if (close > prev_close) return prev_obv + vol;
    if (close < prev_close) return prev_obv - vol;
    return prev_obv;
}
