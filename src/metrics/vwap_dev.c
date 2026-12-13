#include <stdint.h>

double vwap_dev(const double *prices, const double *vols, size_t n) {
    double pv = 0.0, v = 0.0;
    for (size_t i = 0; i < n; i++) {
        pv += prices[i] * vols[i];
        v += vols[i];
    }
    double vwap = v > 0.0 ? pv / v : 0.0;
    double dev = 0.0;
    for (size_t i = 0; i < n; i++) dev += (prices[i] - vwap) * vols[i];
    return v > 0.0 ? dev / v : 0.0;
}
#include <stddef.h>

/* Paper-only VWAP deviation metric (freestanding C11) */
double vwap_deviation(const double *prices, const double *volumes, size_t n) {
    if (!prices || !volumes || n == 0) return 0.0;
    double pv_sum = 0.0;
    double v_sum = 0.0;
    for (size_t i = 0; i < n; ++i) {
        pv_sum += prices[i] * volumes[i];
        v_sum += volumes[i];
    }
    if (v_sum == 0.0) return 0.0;
    double vwap = pv_sum / v_sum;
    double dev_sum = 0.0;
    for (size_t i = 0; i < n; ++i) {
        double d = prices[i] - vwap;
        dev_sum += d * d * volumes[i];
    }
    return dev_sum / v_sum;
}
