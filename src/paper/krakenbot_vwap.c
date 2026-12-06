#include <stdint.h>

double vwap_deviation(const double *prices, const double *volumes, size_t n) {
    if (!n) return 0.0;
    double pv = 0.0, v = 0.0;
    for (size_t i = 0; i < n; i++) {
        pv += prices[i] * volumes[i];
        v += volumes[i];
    }
    double vwap = pv / v;
    return (prices[n-1] - vwap) / vwap;
}
