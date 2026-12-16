#include <stddef.h>

/* paper-only VWAP for intraday sim; no libc, no secrets */
double vwap(const double *prices, const double *volumes, size_t n) {
    double pv = 0.0, v = 0.0;
    for (size_t i = 0; i < n; ++i) {
        pv += prices[i] * volumes[i];
        v += volumes[i];
    }
    return (v > 0.0) ? (pv / v) : 0.0;
}
#include <stddef.h>

double cios_vwap(const double *p, const double *v, size_t n) {
    double pv = 0.0, vol = 0.0;
    for (size_t i = 0; i < n; i++) {
        pv += p[i] * v[i];
        vol += v[i];
    }
    return vol > 0.0 ? pv / vol : 0.0;
}
