#include <stddef.h>

static double mean_variance_backtest(const double *rets, size_t n, double rf) {
    if (!rets || n == 0) return 0.0;
    double sum = 0.0, sumsq = 0.0;
    for (size_t i = 0; i < n; ++i) {
        double r = rets[i] - rf;
        sum += r;
        sumsq += r * r;
    }
    double mu = sum / n;
    double var = (sumsq / n) - (mu * mu);
    return (var > 0.0) ? (mu / var) : 0.0;
}
