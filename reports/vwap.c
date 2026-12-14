#include <stddef.h>

double vwap(const double *prices, const double *volumes, size_t n) {
    double pv = 0.0, v = 0.0;
    for (size_t i = 0; i < n; i++) { pv += prices[i] * volumes[i]; v += volumes[i]; }
    return v > 0.0 ? pv / v : 0.0;
}
/* paper kraken vwap metric */
static double vwap(const double *p, const double *v, int n) {
    double pv = 0.0, vv = 0.0;
    for (int i = 0; i < n; i++) { pv += p[i] * v[i]; vv += v[i]; }
    return vv > 0.0 ? pv / vv : 0.0;
}
