#include <stdint.h>

static int regime_switch_backtest(const int32_t *prices, size_t n, int32_t threshold) {
    if (!prices || n < 2) return 0;
    int32_t regime = 0;
    int32_t pos = 0;
    for (size_t i = 1; i < n; ++i) {
        int32_t delta = prices[i] - prices[i-1];
        if (delta > threshold) regime = 1;
        else if (delta < -threshold) regime = -1;
        if (regime > 0 && pos <= 0) pos = 1;
        else if (regime < 0 && pos >= 0) pos = -1;
    }
    return pos;
}
