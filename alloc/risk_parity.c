#include <stdint.h>

void risk_parity_weights(uint32_t n, const double *vols, double *weights) {
    double sum = 0.0;
    for (uint32_t i = 0; i < n; i++) {
        if (vols[i] > 0.0) {
            weights[i] = 1.0 / vols[i];
        } else {
            weights[i] = 0.0;
        }
        sum += weights[i];
    }
    if (sum > 0.0) {
        for (uint32_t i = 0; i < n; i++) {
            weights[i] /= sum;
        }
    }
}
