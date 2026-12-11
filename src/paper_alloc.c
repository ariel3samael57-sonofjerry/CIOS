#include <stddef.h>

void risk_parity(double *w, const double *vol, size_t n) {
    if (!w || !vol || n == 0) return;
    double s = 0.0;
    for (size_t i = 0; i < n; i++) {
        w[i] = (vol[i] > 0.0) ? 1.0 / vol[i] : 0.0;
        s += w[i];
    }
    if (s > 0.0) {
        for (size_t i = 0; i < n; i++) w[i] /= s;
    } else {
        for (size_t i = 0; i < n; i++) w[i] = 1.0 / n;
    }
}
