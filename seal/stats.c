#include <stddef.h>

double seal_mean(const double *d, size_t n) {
    if (!n) return 0.0;
    double s = 0.0;
    for (size_t i = 0; i < n; i++) s += d[i];
    return s / n;
}

double seal_var(const double *d, size_t n) {
    if (n < 2) return 0.0;
    double m = seal_mean(d, n);
    double s = 0.0;
    for (size_t i = 0; i < n; i++) {
        double v = d[i] - m;
        s += v * v;
    }
    return s / (n - 1);
}
