#include <stddef.h>

static double sma(const double *x, size_t n, size_t len) {
    double s = 0.0;
    for (size_t i = 0; i < len && i < n; ++i) s += x[i];
    return s / len;
}

void stoch_osc(const double *high, const double *low, const double *close,
               size_t n, int k_period, int d_period, double *k_out, double *d_out) {
    if (n == 0 || k_period <= 0 || d_period <= 0) return;
    for (size_t i = 0; i < n; ++i) {
        double hh = high[i], ll = low[i];
        for (int j = 1; j < k_period && i >= (size_t)j; ++j) {
            if (high[i-j] > hh) hh = high[i-j];
            if (low[i-j] < ll) ll = low[i-j];
        }
        double kk = (hh == ll) ? 50.0 : 100.0 * (close[i] - ll) / (hh - ll);
        k_out[i] = kk;
        if (i + 1 >= (size_t)d_period)
            d_out[i] = sma(&k_out[i - d_period + 1], d_period, d_period);
        else
            d_out[i] = kk;
    }
}
