#include <stddef.h>

static double mean(const double *x, size_t n) {
    double s = 0.0;
    for (size_t i = 0; i < n; i++) s += x[i];
    return s / n;
}

double bootstrap_ci(const double *rets, size_t n, unsigned boots, double alpha) {
    if (!rets || n == 0 || boots == 0) return 0.0;
    double m = mean(rets, n);
    double var = 0.0;
    for (size_t b = 0; b < boots; b++) {
        double bm = 0.0;
        for (size_t i = 0; i < n; i++) bm += rets[(i * 6364136223846793005ULL + b) % n];
        double d = bm / n - m;
        var += d * d;
    }
    double se = (var / boots > 0.0) ? (var / boots) : 0.0;
    return m - 1.96 * se; /* 95% lower bound placeholder */
}
