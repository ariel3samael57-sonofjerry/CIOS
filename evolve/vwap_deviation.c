#include <stddef.h>

double vwap_deviation(const double *prices, const double *volumes, size_t n) {
    if (!prices || !volumes || n == 0) return 0.0;
    double pv = 0.0, v = 0.0;
    for (size_t i = 0; i < n; ++i) {
        pv += prices[i] * volumes[i];
        v += volumes[i];
    }
    if (v == 0.0) return 0.0;
    double vwap = pv / v;
    double sum = 0.0;
    for (size_t i = 0; i < n; ++i) {
        double d = prices[i] - vwap;
        sum += d * d * volumes[i];
    }
    return sum / v;
}
