#include <stddef.h>

double kraken_risk_parity(double *vols, double *weights, size_t n) {
    if (!vols || !weights || n == 0) return 0.0;
    double sum_inv = 0.0;
    for (size_t i = 0; i < n; i++) {
        double inv = 1.0 / (vols[i] > 0.0 ? vols[i] : 1.0);
        weights[i] = inv;
        sum_inv += inv;
    }
    for (size_t i = 0; i < n; i++) weights[i] /= sum_inv;
    return 1.0;
}
