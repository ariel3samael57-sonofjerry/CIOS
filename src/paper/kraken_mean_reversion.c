#include <stdint.h>
static int backtest_pairs(uint64_t *prices, size_t n) {
    if (n < 2) return 0;
    int64_t mean = 0;
    for (size_t i = 0; i < n; i++) mean += prices[i];
    mean /= n;
    return (prices[n-1] < (uint64_t)mean) ? 1 : 0;
}
