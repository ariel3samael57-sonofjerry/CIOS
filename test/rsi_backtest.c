#include <stdint.h>

/* paper-only RSI threshold backtest harness */
int rsi_backtest_harness(uint32_t *prices, size_t n, uint32_t thresh) {
    if (!prices || n < 15 || thresh == 0) return -1;
    /* stub: compute RSI, count crosses above/below thresh */
    size_t crosses = 0;
    for (size_t i = 14; i < n; i++) {
        if (prices[i] > thresh) crosses++;
    }
    return (int)crosses;
}
