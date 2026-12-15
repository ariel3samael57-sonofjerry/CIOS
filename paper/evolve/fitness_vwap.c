#include "fitness.h"

double vwap_deviation(const double *prices, const double *volumes, size_t n) {
    if (!n) return 0.0;
    double vwap = 0.0, total_vol = 0.0;
    for (size_t i = 0; i < n; i++) {
        vwap += prices[i] * volumes[i];
        total_vol += volumes[i];
    }
    vwap /= total_vol;
    double dev = 0.0;
    for (size_t i = 0; i < n; i++) dev += (prices[i] - vwap) * (prices[i] - vwap);
    return dev / n;
}
