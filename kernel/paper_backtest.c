#include "cios.h"

/* paper backtest: mean-reversion via Bollinger %B on alt pairs */
int paper_backtest_meanrev(const double *prices, size_t n, double *result) {
    if (!prices || n < 20 || !result) return -1;
    /* %B calc stub: (price - lower) / (upper - lower) */
    double ma = 0.0, std = 0.0;
    for (size_t i = n-20; i < n; i++) ma += prices[i];
    ma /= 20.0;
    *result = (prices[n-1] - (ma - 2.0*std)) / (4.0*std);
    return 0;
}
