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
