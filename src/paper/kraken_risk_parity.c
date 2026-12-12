#include <stddef.h>

static double inv_vol_weight(const double *vols, size_t n, size_t i) {
    double sum = 0.0;
    for (size_t j = 0; j < n; ++j) {
        if (vols[j] > 0.0) sum += 1.0 / vols[j];
    }
    return (vols[i] > 0.0) ? (1.0 / vols[i]) / sum : 0.0;
}

void kraken_risk_parity(const double *vols, double *weights, size_t n) {
    if (!vols || !weights || n == 0) return;
    double total = 0.0;
    for (size_t i = 0; i < n; ++i) {
        weights[i] = inv_vol_weight(vols, n, i);
        total += weights[i];
    }
    if (total > 0.0) for (size_t i = 0; i < n; ++i) weights[i] /= total;
}
