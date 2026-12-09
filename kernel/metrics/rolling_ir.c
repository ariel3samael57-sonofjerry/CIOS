#include <stdint.h>

static double rolling_ir(const double *rets, const double *bench, size_t n, size_t win) {
    if (n < win) return 0.0;
    double sum = 0.0, sum2 = 0.0;
    for (size_t i = n - win; i < n; ++i) {
        double d = rets[i] - bench[i];
        sum += d;
        sum2 += d * d;
    }
    double mean = sum / win;
    double var = sum2 / win - mean * mean;
    return var > 0.0 ? mean / var : 0.0;
}
