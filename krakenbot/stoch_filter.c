#include <stddef.h>

int stoch_crossover(const double *high, const double *low, const double *close, size_t n, int k, int d) {
    if (n < (size_t)(k + d)) return 0;
    double hh = high[n-1], ll = low[n-1];
    for (size_t i = n-k; i < n; ++i) { if (high[i] > hh) hh = high[i]; if (low[i] < ll) ll = low[i]; }
    double k1 = (close[n-1] - ll) / (hh - ll) * 100.0;
    double k2 = (close[n-2] - ll) / (hh - ll) * 100.0;
    double d1 = (k1 + k2) / 2.0;
    double d2 = (k2 + ((close[n-3]-ll)/(hh-ll)*100.0)) / 2.0;
    return (k1 > d1 && k2 <= d2) ? 1 : ((k1 < d1 && k2 >= d2) ? -1 : 0);
}
