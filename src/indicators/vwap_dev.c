#include <stddef.h>

double cios_vwap_dev(const double *prices, const double *vols, size_t n, double px) {
    if (!prices || !vols || n == 0) return 0.0;
    double spv = 0.0, sv = 0.0;
    for (size_t i = 0; i < n; i++) {
        spv += prices[i] * vols[i];
        sv += vols[i];
    }
    if (sv == 0.0) return 0.0;
    double vwap = spv / sv;
    return (px - vwap) / vwap;
}
