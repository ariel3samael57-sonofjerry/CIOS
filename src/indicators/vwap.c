double vwap(const double *prices, const double *volumes, size_t n) {
    double pv = 0.0, v = 0.0;
    for (size_t i = 0; i < n; i++) {
        pv += prices[i] * volumes[i];
        v += volumes[i];
    }
    return v > 0.0 ? pv / v : 0.0;
}
#include <stdint.h>

static double vwap(double *prices, double *vols, size_t n) {
    double pv = 0.0, v = 0.0;
    for (size_t i = 0; i < n; i++) {
        pv += prices[i] * vols[i];
        v += vols[i];
    }
    return v > 0.0 ? pv / v : 0.0;
}

/* paper backtest stub: call vwap on test vectors */
