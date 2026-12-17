#include <stdint.h>

double stoch_osc(const double *high, const double *low, const double *close,
                 size_t len, int period) {
    if (len < (size_t)period || period < 1) return 0.0;
    double hh = high[len-1], ll = low[len-1];
    for (int i = 1; i < period && i < (int)len; ++i) {
        if (high[len-1-i] > hh) hh = high[len-1-i];
        if (low[len-1-i] < ll) ll = low[len-1-i];
    }
    double denom = hh - ll;
    return denom > 0.0 ? 100.0 * (close[len-1] - ll) / denom : 50.0;
}

static double stoch_osc(const double *high, const double *low, const double *close, size_t n, size_t period) {
    if (n < period) return 50.0;
    double hh = high[n-1], ll = low[n-1];
    for (size_t i = n-period; i < n; ++i) {
        if (high[i] > hh) hh = high[i];
        if (low[i] < ll) ll = low[i];
    }
    double k = (close[n-1] - ll) / (hh - ll) * 100.0;
    return k < 0.0 ? 0.0 : (k > 100.0 ? 100.0 : k);
}

double cios_fitness_stoch(const double *high, const double *low, const double *close, size_t len) {
    if (len == 0) return 0.0;
    return stoch_osc(high, low, close, len, 14);
}

/* paper-only stochastic crossover filter */
double stoch_filter(double close, double low_n, double high_n, double d) {
    if (high_n == low_n) return 0.0;
    double k = 100.0 * (close - low_n) / (high_n - low_n);
    if (k > d) return 1.0;
    if (k < d) return -1.0;
    return 0.0;
}
