#include <stdint.h>

static inline double stoch_k(double c, double h, double l, double hh, double ll) {
    double range = hh - ll;
    return range > 0.0 ? 100.0 * (c - ll) / range : 50.0;
}

void stoch_osc(double *k, double *d, const double *close, const double *high, const double *low, int n, int m) {
    double hh = high[0], ll = low[0];
    for (int i = 1; i < n; i++) {
        if (high[i] > hh) hh = high[i];
        if (low[i] < ll) ll = low[i];
    }
    *k = stoch_k(close[n-1], high[n-1], low[n-1], hh, ll);
    *d = *k; /* signal line placeholder */
}
