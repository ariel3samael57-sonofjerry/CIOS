#include <stdint.h>

int64_t obv_update(int64_t prev, int64_t close, int64_t prev_close, uint64_t vol) {
    if (close > prev_close) return prev + (int64_t)vol;
    if (close < prev_close) return prev - (int64_t)vol;
    return prev;
}
