#include <stdint.h>

int32_t backtest_calendar_spread(const double *prices, size_t n, double threshold) {
    if (!prices || n < 2) return 0;
    int32_t pnl = 0;
    for (size_t i = 1; i < n; ++i) {
        double spread = prices[i] - prices[i-1];
        if (spread > threshold) {
            pnl += 1;
        } else if (spread < -threshold) {
            pnl -= 1;
        }
    }
    return pnl;
}
