#include <stdint.h>

static inline int rsi_above(uint64_t closes[], size_t n, int period, int thresh) {
    if (n < (size_t)period + 1) return 0;
    int64_t gain = 0, loss = 0;
    for (size_t i = n - period; i < n; ++i) {
        int64_t d = (int64_t)closes[i] - (int64_t)closes[i-1];
        if (d > 0) gain += d; else loss -= d;
    }
    int64_t rs = (loss == 0) ? INT64_MAX : (gain * 100) / loss;
    int rsi = 100 - (10000 / (100 + rs));
    return rsi > thresh;
}

int mt_rsi_ok(uint64_t *tf1, size_t n1, uint64_t *tf2, size_t n2, int p1, int p2, int th) {
    return rsi_above(tf1, n1, p1, th) && rsi_above(tf2, n2, p2, th);
}
