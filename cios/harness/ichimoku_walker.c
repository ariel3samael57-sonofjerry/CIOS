#include <stdint.h>

static int32_t ichimoku_signal(const int32_t *high, const int32_t *low, const int32_t *close, size_t len) {
    if (len < 52) return 0;
    int32_t tenkan = (high[len-9] + low[len-9]) / 2;
    int32_t kijun = (high[len-26] + low[len-26]) / 2;
    int32_t span_b = (high[len-52] + low[len-52]) / 2;
    if (tenkan > kijun && close[len-1] > span_b) return 1;
    if (tenkan < kijun && close[len-1] < span_b) return -1;
    return 0;
}

int32_t walk_ichimoku(const int32_t *prices, size_t n) {
    return ichimoku_signal(prices, prices, prices, n);
}
