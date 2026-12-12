#include "cios.h"

static int mean_rev_backtest(const double *prices, size_t n) {
    if (n < 2) return 0;
    double mean = 0.0;
    for (size_t i = 0; i < n; i++) mean += prices[i];
    mean /= n;
    int signals = 0;
    for (size_t i = 1; i < n; i++)
        if ((prices[i-1] > mean && prices[i] < mean) ||
            (prices[i-1] < mean && prices[i] > mean)) signals++;
    return signals;
}
