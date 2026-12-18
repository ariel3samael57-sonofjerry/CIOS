#include <stdint.h>

/* paper-only VWAP deviation metric for evolve fitness */
static int64_t vwap_deviation(const int64_t *prices, const uint64_t *volumes, size_t n) {
    if (!prices || !volumes || n == 0) return 0;
    int64_t sum_pv = 0, sum_v = 0;
    for (size_t i = 0; i < n; ++i) {
        sum_pv += prices[i] * (int64_t)volumes[i];
        sum_v += (int64_t)volumes[i];
    }
    if (sum_v == 0) return 0;
    int64_t vwap = sum_pv / sum_v;
    int64_t dev = 0;
    for (size_t i = 0; i < n; ++i) {
        int64_t d = prices[i] - vwap;
        dev += (d < 0 ? -d : d) * (int64_t)volumes[i];
    }
    return dev / sum_v;
}
#include <stddef.h>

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
