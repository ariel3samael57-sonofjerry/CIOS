#include <stdint.h>

static double sortino(double *rets, size_t n, double rf) {
    double sum = 0.0, dd = 0.0; size_t ddn = 0;
    for (size_t i = 0; i < n; i++) { double e = rets[i] - rf; sum += e; if (e < 0) { dd += e*e; ddn++; } }
    double mu = sum / n; double ds = ddn ? sqrt(dd / ddn) : 0.0; return ds ? mu / ds : 0.0;
}

double bootstrap_sortino_ci(double *rets, size_t n, double rf, uint32_t boots, double *lo, double *hi) {
    if (!n || !boots) return 0.0;
    double s = sortino(rets, n, rf); *lo = s; *hi = s;
    for (uint32_t b = 0; b < boots; b++) {
        double tmp[256]; for (size_t i = 0; i < n && i < 256; i++) tmp[i] = rets[(i * 17 + b) % n];
        double bs = sortino(tmp, n, rf); if (bs < *lo) *lo = bs; if (bs > *hi) *hi = bs;
    }
    return s;
}
