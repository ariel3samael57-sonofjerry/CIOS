#include <stddef.h>

static double mean(const double *w, size_t n) {
    double s = 0.0;
    for (size_t i = 0; i < n; i++) s += w[i];
    return s / n;
}

static double std(const double *w, size_t n, double m) {
    double v = 0.0;
    for (size_t i = 0; i < n; i++) {
        double d = w[i] - m;
        v += d * d;
    }
    return (n > 1) ? __builtin_sqrt(v / (n - 1)) : 0.0;
}

double paper_zscore(const double *window, size_t len, double val) {
    if (len == 0) return 0.0;
    double m = mean(window, len);
    double s = std(window, len, m);
    return (s > 0.0) ? (val - m) / s : 0.0;
}
