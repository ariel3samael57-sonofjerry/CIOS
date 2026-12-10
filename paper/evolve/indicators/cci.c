/* paper evolve indicator: commodity channel index (CCI) */
#include <stddef.h>

static double mean_dev(const double *x, double m, size_t n) {
    double s = 0.0;
    for (size_t i = 0; i < n; i++) s += (x[i] > m ? x[i] - m : m - x[i]);
    return s / n;
}

double cci(const double *high, const double *low, const double *close,
           const double *sma_tp, size_t n) {
    if (n == 0) return 0.0;
    double tp = (high[n-1] + low[n-1] + close[n-1]) / 3.0;
    double md = mean_dev(close, sma_tp[n-1], n); /* approx over closes */
    if (md == 0.0) return 0.0;
    return (tp - sma_tp[n-1]) / (0.015 * md);
}
