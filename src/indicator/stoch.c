#include <stdint.h>

static inline double stoch_osc(const double *high, const double *low, const double *close, int n, int k_period) {
    if (n < k_period) return 50.0;
    double hh = high[0], ll = low[0];
    for (int i = 1; i < k_period; i++) {
        if (high[i] > hh) hh = high[i];
        if (low[i] < ll) ll = low[i];
    }
    double k = (hh == ll) ? 50.0 : 100.0 * (close[0] - ll) / (hh - ll);
    return k;
}
