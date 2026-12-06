#include <stddef.h>

double parabolic_sar(const double *high, const double *low, size_t n, double af_step, double af_max) {
    if (!high || !low || n < 2) return 0.0;
    double sar = low[0];
    double af = af_step;
    double ep = high[0];
    for (size_t i = 1; i < n; ++i) {
        sar = sar + af * (ep - sar);
        if (high[i] > ep) ep = high[i];
        if (af < af_max) af += af_step;
    }
    return sar;
}
