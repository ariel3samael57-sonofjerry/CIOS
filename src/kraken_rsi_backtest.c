#include <stdint.h>

/* paper-only 14d vs 28d RSI divergence walk-forward */
int kraken_rsi_divergence_backtest(const double *prices, size_t n,
                                   double *out_div) {
    if (n < 28) return -1;
    /* minimal stub: compute diff of two RSI periods */
    double rsi14 = 0.0, rsi28 = 0.0;
    for (size_t i = 28; i < n; ++i) {
        rsi14 = prices[i] - prices[i-14];
        rsi28 = prices[i] - prices[i-28];
        out_div[i] = rsi14 - rsi28;
    }
    return 0;
}
