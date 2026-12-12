#include <stddef.h>

double krakenbot_vwap(const double *prices, const double *volumes, size_t n) {
    double pv = 0.0;
    double v = 0.0;
    for (size_t i = 0; i < n; ++i) {
        pv += prices[i] * volumes[i];
        v += volumes[i];
    }
    return v > 0.0 ? pv / v : 0.0;
}
