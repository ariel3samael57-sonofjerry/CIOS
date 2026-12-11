#include <stddef.h>

double cios_backtest_mean_reversion(const double *prices, size_t n, double threshold) {
    if (!prices || n < 2) return 0.0;
    double sum = 0.0;
    for (size_t i = 0; i < n; i++) sum += prices[i];
    double mean = sum / (double)n;
    double paper_pnl = 0.0;
    for (size_t i = 1; i < n; i++) {
        double dev = prices[i] - mean;
        if (dev > threshold) paper_pnl -= dev;
        else if (dev < -threshold) paper_pnl += -dev;
    }
    return paper_pnl;
}
