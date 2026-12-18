#include <stdint.h>

static int32_t mean_rev_vol_backtest(const int32_t *prices, int32_t n, int32_t window, int32_t vol_thresh) {
    if (n < window + 2) return 0;
    int32_t pos = 0, pnl = 0;
    for (int32_t i = window; i < n; ++i) {
        int32_t sum = 0;
        for (int32_t j = i - window; j < i; ++j) sum += prices[j];
        int32_t mean = sum / window;
        int32_t dev = prices[i] - mean;
        int32_t vol = (prices[i] > prices[i-1] ? prices[i]-prices[i-1] : prices[i-1]-prices[i]);
        if (vol > vol_thresh) continue;
        if (dev < 0 && pos <= 0) pos = 1;
        else if (dev > 0 && pos >= 0) pos = -1;
        pnl += pos * (prices[i] - prices[i-1]);
    }
    return pnl;
}
