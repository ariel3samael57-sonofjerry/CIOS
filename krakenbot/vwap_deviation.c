#include <stdint.h>

double vwap_deviation(const double *prices, const double *volumes, size_t n) {
    if (n == 0) return 0.0;
    double tpv = 0.0, tv = 0.0, sumsq = 0.0;
    for (size_t i = 0; i < n; ++i) {
        tpv += prices[i] * volumes[i];
        tv += volumes[i];
    }
    double vwap = tpv / tv;
    for (size_t i = 0; i < n; ++i) {
        double d = prices[i] - vwap;
        sumsq += d * d * volumes[i];
    }
    return (tv > 0.0) ? (sumsq / tv) : 0.0;
}
