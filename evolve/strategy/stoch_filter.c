#include <stdint.h>

int stoch_crossover(const double *high, const double *low, const double *close, size_t n, int period) {
    if (n < (size_t)period + 1) return 0;
    double k_prev = 0.0, d_prev = 0.0;
    for (size_t i = period; i < n; ++i) {
        double hh = high[i], ll = low[i];
        for (size_t j = i - period + 1; j <= i; ++j) {
            if (high[j] > hh) hh = high[j];
            if (low[j] < ll) ll = low[j];
        }
        double k = ((close[i] - ll) / (hh - ll)) * 100.0;
        double d = (k_prev + k) / 2.0;
        if (k_prev < d_prev && k > d) return 1;
        k_prev = k; d_prev = d;
    }
    return 0;
}
