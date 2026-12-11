#include <stdint.h>

/* paper-only OBV filter for position sizing; no mainnet, no keys */
int64_t paper_obv_filter(int64_t prev_obv, int64_t close, int64_t prev_close, int64_t volume) {
    if (close > prev_close) {
        return prev_obv + volume;
    } else if (close < prev_close) {
        return prev_obv - volume;
    }
    return prev_obv;
}

int paper_position_sizing_ok(int64_t obv, int64_t threshold) {
    return obv >= threshold;
}
