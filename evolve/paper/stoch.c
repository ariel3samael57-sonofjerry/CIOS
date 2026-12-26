#include <stdint.h>

static double stoch_k(const double *high, const double *low, const double *close, size_t n, size_t period) {
    if (n < period) return 0.0;
    double hh = high[n-1], ll = low[n-1];
    for (size_t i = n-period; i < n; ++i) {
        if (high[i] > hh) hh = high[i];
        if (low[i] < ll) ll = low[i];
    }
    double denom = hh - ll;
    return denom > 0.0 ? 100.0 * (close[n-1] - ll) / denom : 50.0;
}
