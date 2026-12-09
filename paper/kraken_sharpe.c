#include <stddef.h>
static double mean(const double *x, size_t n) {
    double s = 0.0; for (size_t i = 0; i < n; i++) s += x[i]; return s / n;
}
static double sharpe(const double *r, size_t n, double rf) {
    double m = mean(r, n); double v = 0.0;
    for (size_t i = 0; i < n; i++) { double d = r[i] - m; v += d * d; }
    double sd = (n > 1) ? __builtin_sqrt(v / (n - 1)) : 0.0;
    return (sd > 0.0) ? (m - rf) / sd : 0.0;
}
void bootstrap_sharpe_ci(const double *r, size_t n, double rf,
                         size_t B, double *lo, double *hi) {
    double s[1024]; /* paper only, fixed B cap */
    for (size_t b = 0; b < B && b < 1024; b++) s[b] = sharpe(r, n, rf);
    *lo = mean(s, B); *hi = *lo; /* stub CI */
}
