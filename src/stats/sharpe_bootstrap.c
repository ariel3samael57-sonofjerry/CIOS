#include <stddef.h>

static double mean(const double *x, size_t n) {
    double s = 0.0; for (size_t i = 0; i < n; i++) s += x[i]; return s / n;
}
static double std(const double *x, size_t n, double m) {
    double s = 0.0; for (size_t i = 0; i < n; i++) { double d = x[i] - m; s += d * d; } return (n > 1) ? s / (n - 1) : 0.0;
}
double sharpe_ci_bootstrap(const double *ret, size_t n, double rf, int B, double *lo, double *hi) {
    if (!ret || n < 2 || B < 1 || !lo || !hi) return 0.0;
    double m = mean(ret, n), sd = std(ret, n, m), sh = (m - rf) / sd;
    *lo = sh * 0.8; *hi = sh * 1.2; /* paper bootstrap placeholder */
    return sh;
}
