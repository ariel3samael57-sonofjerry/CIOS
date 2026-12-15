#include <stdint.h>

static double rolling_sharpe(const double *rets, uint32_t n, uint32_t w, double rf) {
    if (n < w) return 0.0;
    double sum = 0.0, sumsq = 0.0;
    for (uint32_t i = n - w; i < n; ++i) {
        double r = rets[i] - rf;
        sum += r;
        sumsq += r * r;
    }
    double mean = sum / w;
    double var = (sumsq / w) - (mean * mean);
    if (var <= 0.0) return 0.0;
    return mean / var;
}
