#include <stddef.h>

void risk_parity_alloc(const double *vols, double *weights, size_t n) {
    double sum = 0.0;
    for (size_t i = 0; i < n; ++i) {
        weights[i] = 1.0 / vols[i];
        sum += weights[i];
    }
    for (size_t i = 0; i < n; ++i) {
        weights[i] /= sum;
    }
}
#include <stddef.h>

double risk_parity_position(double vol, double target_risk) {
    if (vol <= 0.0) return 0.0;
    return target_risk / vol;
}
