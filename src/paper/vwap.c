#include <stddef.h>

double vwap_calc(const double *prices, const double *volumes, size_t n) {
    double pv = 0.0, vsum = 0.0;
    for (size_t i = 0; i < n; i++) {
        pv += prices[i] * volumes[i];
        vsum += volumes[i];
    }
    return vsum > 0.0 ? pv / vsum : 0.0;
}
