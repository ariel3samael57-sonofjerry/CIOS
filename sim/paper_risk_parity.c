#include <stdint.h>

/* paper risk parity allocator: equal risk contrib, simulated only */
void paper_risk_parity(double *weights, const double *vols, int n) {
    if (!weights || !vols || n <= 0) return;
    double inv = 0.0;
    for (int i = 0; i < n; i++) {
        if (vols[i] > 0.0) inv += 1.0 / vols[i];
    }
    if (inv <= 0.0) inv = 1.0;
    for (int i = 0; i < n; i++) {
        weights[i] = (vols[i] > 0.0) ? (1.0 / vols[i]) / inv : 0.0;
    }
}
