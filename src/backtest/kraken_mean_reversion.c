#include <stddef.h>

static double mean(const double *p, size_t n) {
    double s = 0.0; for (size_t i = 0; i < n; i++) s += p[i]; return s / n;
}

int backtest_mean_reversion(const double *prices, size_t n, double threshold) {
    if (n < 2) return 0;
    double m = mean(prices, n);
    int signals = 0;
    for (size_t i = 1; i < n; i++) {
        double dev = prices[i] - m;
        if (dev < -threshold) signals++;
        else if (dev > threshold) signals--;
    }
    return signals;
}
