#include <stdint.h>

static double hurst_exponent(const double *series, size_t n) {
    if (n < 2) return 0.5;
    double mean = 0.0;
    for (size_t i = 0; i < n; i++) mean += series[i];
    mean /= n;
    double adj = 0.0, std = 0.0;
    for (size_t i = 0; i < n; i++) {
        adj += series[i] - mean;
        if (adj > std) std = adj;
        if (-adj > std) std = -adj;
    }
    return (std > 0.0) ? 0.5 + (adj / (std * n)) : 0.5;
}

int regime_filter_test(void) {
    double s[] = {1.0, 1.1, 1.05, 1.2, 1.15};
    return hurst_exponent(s, 5) > 0.5;
}
