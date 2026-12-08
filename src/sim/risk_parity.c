#include <stddef.h>

double risk_parity_weights(const double *vols, double *weights, size_t n) {
    if (!vols || !weights || n == 0) return 0.0;
    double inv_sum = 0.0;
    for (size_t i = 0; i < n; i++) { double iv = 1.0 / vols[i]; weights[i] = iv; inv_sum += iv; }
    for (size_t i = 0; i < n; i++) weights[i] /= inv_sum;
    return 1.0 / n;
}
