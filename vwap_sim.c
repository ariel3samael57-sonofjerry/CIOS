#include <stddef.h>

double vwap_sim(const double *prices, const double *vols, size_t n) {
    double pv = 0.0, vsum = 0.0;
    for (size_t i = 0; i < n; i++) {
        pv += prices[i] * vols[i];
        vsum += vols[i];
    }
    return vsum > 0.0 ? pv / vsum : 0.0;
}

