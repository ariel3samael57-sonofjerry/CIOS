#include <stddef.h>

double cios_stochastic_oscillator(const double *high, const double *low, const double *close, size_t len, int period) {
    if (!high || !low || !close || len < (size_t)period || period <= 0) return 0.0;
    double hh = high[len-1], ll = low[len-1];
    for (int i = 1; i < period && i < (int)len; ++i) {
        if (high[len-1-i] > hh) hh = high[len-1-i];
        if (low[len-1-i] < ll) ll = low[len-1-i];
    }
    double denom = hh - ll;
    if (denom == 0.0) return 50.0;
    return 100.0 * (close[len-1] - ll) / denom;
}
