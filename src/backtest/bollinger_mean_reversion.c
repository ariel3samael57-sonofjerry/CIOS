#include "bollinger.h"

int backtest_mean_reversion_bollinger_squeeze(const double *prices, size_t n) {
    if (!prices || n < 20) return -1;
    BollingerBands bb;
    compute_bollinger(prices, n, 20, 2.0, &bb);
    for (size_t i = 20; i < n; ++i) {
        double width = bb.upper[i] - bb.lower[i];
        if (width < 0.01 * bb.middle[i] && prices[i] < bb.lower[i]) {
            return 1; /* squeeze + mean-reversion entry signal */
        }
    }
    return 0;
}
