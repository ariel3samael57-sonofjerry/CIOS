#include <stdint.h>

static int32_t wma(const int32_t *p, int n, int len) {
    int64_t s = 0, w = 0;
    for (int i = 0; i < len && i < n; ++i) {
        int32_t wt = len - i;
        s += (int64_t)p[i] * wt;
        w += wt;
    }
    return w ? (int32_t)(s / w) : 0;
}

int32_t hull_ma(const int32_t *prices, int n, int period) {
    if (period < 2 || n < period) return 0;
    int h = period / 2;
    int32_t w1 = wma(prices, n, h);
    int32_t w2 = wma(prices, n, period);
    int32_t diff = 2 * w1 - w2;
    int sq = 0; while (sq * sq < period) ++sq;
    return wma(&diff, 1, sq);
}
