#include <stddef.h>

double vwap_deviation(const double *prices, const double *volumes, size_t n) {
    if (!prices || !volumes || n == 0) return 0.0;
    double sum_pv = 0.0, sum_v = 0.0;
    for (size_t i = 0; i < n; ++i) {
        sum_pv += prices[i] * volumes[i];
        sum_v += volumes[i];
    }
    if (sum_v == 0.0) return 0.0;
    double vwap = sum_pv / sum_v;
    double dev = 0.0;
    for (size_t i = 0; i < n; ++i) dev += (prices[i] - vwap) * (prices[i] - vwap);
    return dev / n;
}
