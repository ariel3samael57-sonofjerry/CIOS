#include <stddef.h>

void cov_matrix(const double *x, const double *y, size_t n, double *out) {
    if (n == 0) { out[0] = out[1] = out[2] = out[3] = 0.0; return; }
    double mx = 0.0, my = 0.0;
    for (size_t i = 0; i < n; i++) { mx += x[i]; my += y[i]; }
    mx /= n; my /= n;
    double vxx = 0.0, vxy = 0.0, vyy = 0.0;
    for (size_t i = 0; i < n; i++) {
        double dx = x[i] - mx, dy = y[i] - my;
        vxx += dx * dx; vxy += dx * dy; vyy += dy * dy;
    }
    out[0] = vxx / n; out[1] = vxy / n; out[2] = vxy / n; out[3] = vyy / n;
}
