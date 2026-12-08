#include <stdint.h>

int backtest_mean_reversion(uint64_t *prices, size_t n, int64_t threshold) {
    if (!prices || n < 2) return 0;
    int64_t mean = 0;
    for (size_t i = 0; i < n; i++) mean += prices[i];
    mean /= (int64_t)n;
    for (size_t i = 1; i < n; i++) {
        if (prices[i] - mean > threshold) return 1;
    }
    return 0;
}
