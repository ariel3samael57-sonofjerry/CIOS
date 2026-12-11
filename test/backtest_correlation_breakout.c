#include <stdint.h>

int32_t correlation_breakout_backtest(const double *prices, size_t n, double threshold) {
    if (n < 3) return 0;
    double sum = 0.0, sumsq = 0.0;
    for (size_t i = 0; i < n; i++) {
        sum += prices[i];
        sumsq += prices[i] * prices[i];
    }
    double mean = sum / n;
    double var = sumsq / n - mean * mean;
    if (var <= 0.0) return 0;
    double std = (var > 0.0) ? __builtin_sqrt(var) : 0.0;
    double last = prices[n-1];
    return (last > mean + threshold * std) ? 1 : ((last < mean - threshold * std) ? -1 : 0);
}
