#include <stddef.h>

double cios_rolling_beta(const double *r, const double *b, size_t n) {
    double cov = 0.0, var = 0.0;
    for (size_t i = 0; i < n; ++i) {
        cov += r[i] * b[i];
        var += b[i] * b[i];
    }
    return var > 0.0 ? cov / var : 0.0;
}
