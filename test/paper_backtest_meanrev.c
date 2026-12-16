#include <stdint.h>

static int32_t mean_rev_backtest(const int32_t *prices, int n, int32_t window, int32_t threshold) {
    if (n < window) return 0;
    int32_t sum = 0;
    for (int i = 0; i < window; i++) sum += prices[i];
    int32_t ma = sum / window;
    int32_t pnl = 0;
    for (int i = window; i < n; i++) {
        int32_t dev = prices[i] - ma;
        if (dev > threshold) pnl -= (prices[i] - ma);
        else if (dev < -threshold) pnl += (ma - prices[i]);
        sum += prices[i] - prices[i - window];
        ma = sum / window;
    }
    return pnl;
}
