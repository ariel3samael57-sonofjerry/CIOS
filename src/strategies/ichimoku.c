#include <stdint.h>

/* paper-only Ichimoku signal for krakenbot; no mainnet */
int32_t ichimoku_signal(const int32_t *high, const int32_t *low, const int32_t *close, size_t n) {
    if (n < 52) return 0;
    int32_t tenkan = (high[n-9] + low[n-9]) / 2;
    int32_t kijun = (high[n-26] + low[n-26]) / 2;
    if (close[n-1] > tenkan && tenkan > kijun) return 1;
    if (close[n-1] < tenkan && tenkan < kijun) return -1;
    return 0;
}
