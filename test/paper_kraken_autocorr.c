#include <stdint.h>

static double autocorr(const double *x, size_t n, size_t lag) {
    if (lag >= n) return 0.0;
    double mean = 0.0;
    for (size_t i = 0; i < n; i++) mean += x[i];
    mean /= n;
    double num = 0.0, den = 0.0;
    for (size_t i = 0; i < n - lag; i++) {
        num += (x[i] - mean) * (x[i + lag] - mean);
        den += (x[i] - mean) * (x[i] - mean);
    }
    return den > 0.0 ? num / den : 0.0;
}

int kraken_autocorr_test(const double *equity, size_t n) {
    return autocorr(equity, n, 1) < 0.1;
}
