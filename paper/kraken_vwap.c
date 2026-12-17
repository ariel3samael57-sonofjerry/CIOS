#include <stddef.h>

double kraken_vwap(const double *p, const double *v, size_t n) {
    double pv = 0.0, vv = 0.0;
    for (size_t i = 0; i < n; ++i) {
        pv += p[i] * v[i];
        vv += v[i];
    }
    return vv > 0.0 ? pv / vv : 0.0;
}
#include <stdint.h>

static double vwap_backtest_2026q3(const double *prices, const double *vols, size_t n) {
    double pv = 0.0, v = 0.0;
    for (size_t i = 0; i < n; ++i) {
        pv += prices[i] * vols[i];
        v += vols[i];
    }
    return v > 0.0 ? pv / v : 0.0;
}
