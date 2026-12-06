#include <stddef.h>

double stochastic_oscillator(const double *high, const double *low, const double *close, size_t len, int period) {
    if (len < (size_t)period || period <= 0) return 0.0;
    double hh = high[len-1], ll = low[len-1];
    for (int i = 1; i < period; ++i) {
        if (high[len-i] > hh) hh = high[len-i];
        if (low[len-i] < ll) ll = low[len-i];
    }
    double k = (hh == ll) ? 50.0 : 100.0 * (close[len-1] - ll) / (hh - ll);
    return k;
}
