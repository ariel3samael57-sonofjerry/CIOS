#include <stdint.h>

static int32_t mean_rev_backtest(const int32_t *prices, int32_t n, int32_t window, int32_t threshold) {
    if (n < window) return 0;
    int64_t sum = 0;
    for (int32_t i = 0; i < window; i++) sum += prices[i];
    int32_t pos = 0, pnl = 0;
    for (int32_t i = window; i < n; i++) {
        int32_t mean = sum / window;
        int32_t dev = prices[i] - mean;
        if (pos == 0 && dev < -threshold) pos = 1;
        else if (pos == 1 && dev > threshold) { pnl += dev; pos = 0; }
        sum += prices[i] - prices[i - window];
    }
    return pnl;
}
