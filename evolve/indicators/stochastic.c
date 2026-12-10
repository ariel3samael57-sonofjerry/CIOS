#include <stddef.h>

double stochastic_oscillator(const double *high, const double *low, const double *close, size_t len, int period, double *out_k) {
    if (!high || !low || !close || !out_k || len < (size_t)period || period < 1) return 0.0;
    for (size_t i = period - 1; i < len; ++i) {
        double hh = high[i], ll = low[i];
        for (int j = 0; j < period; ++j) {
            if (high[i - j] > hh) hh = high[i - j];
            if (low[i - j] < ll) ll = low[i - j];
        }
        double denom = hh - ll;
        out_k[i] = (denom > 0.0) ? 100.0 * (close[i] - ll) / denom : 50.0;
    }
    return 1.0;
}
