#include <stddef.h>

static double rv_sum_sq(const double *r, size_t n) {
    double s = 0.0;
    for (size_t i = 0; i < n; ++i)
        s += r[i] * r[i];
    return s;
}

double kraken_realized_vol(const double *log_ret, size_t n) {
    return rv_sum_sq(log_ret, n);
}
