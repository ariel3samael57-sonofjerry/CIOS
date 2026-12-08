#include <stddef.h>

double stochastic_oscillator(const double *high, const double *low, const double *close, size_t len, int lookback) {
    if (len < (size_t)lookback || lookback < 1) return 0.0;
    double hh = high[len-1], ll = low[len-1];
    for (int i = 1; i < lookback && i < (int)len; ++i) {
        if (high[len-1-i] > hh) hh = high[len-1-i];
        if (low[len-1-i] < ll) ll = low[len-1-i];
    }
    double denom = hh - ll;
    return denom > 0.0 ? 100.0 * (close[len-1] - ll) / denom : 50.0;
}
