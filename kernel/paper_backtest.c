#include "cios.h"

bool paper_overnight_gap_risk(const double close, const double next_open) {
    const double gap = (next_open - close) / close;
    return gap > 0.02 || gap < -0.02;
}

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
