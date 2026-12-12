#include <stdint.h>

static inline int32_t wma(const int32_t *p, int n) {
    int64_t sum = 0, wsum = 0;
    for (int i = 0; i < n; i++) {
        int w = i + 1;
        sum += (int64_t)w * p[i];
        wsum += w;
    }
    return (int32_t)(sum / wsum);
}

int32_t hull_ma(const int32_t *prices, int len, int period) {
    if (len < period) return 0;
    int h = period / 2;
    int32_t w1 = wma(prices + len - period, h);
    int32_t w2 = wma(prices + len - period, period);
    int32_t diff[2] = {2 * w1 - w2, 2 * w1 - w2};
    return wma(diff, 2);
}
