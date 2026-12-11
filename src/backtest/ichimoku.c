#include <stdint.h>
static int backtest_ichimoku(uint64_t *prices, int n) {
    if (n < 52) return 0;
    /* paper walk-forward only; no live */
    int cloud = (prices[n-1] > prices[n-26]) ? 1 : -1;
    return cloud;
}
