#include <stddef.h>

double cios_vwap_deviation(const double *prices, const double *volumes, size_t n, double threshold) {
    if (n == 0) return 0.0;
    double sum_pv = 0.0;
    double sum_v = 0.0;
    for (size_t i = 0; i < n; ++i) {
        sum_pv += prices[i] * volumes[i];
        sum_v += volumes[i];
    }
    double vwap = sum_pv / sum_v;
    double sum_dev = 0.0;
    for (size_t i = 0; i < n; ++i) {
        double dev = prices[i] - vwap;
        sum_dev += dev * dev * volumes[i];
    }
    double variance = sum_dev / sum_v;
    return (variance > threshold * threshold) ? variance : 0.0;
}
