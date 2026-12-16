#include <stddef.h>

static int cmp_dbl(const void *a, const void *b) {
    double da = *(const double*)a, db = *(const double*)b;
    return (da > db) - (da < db);
}

double cios_var(double *returns, size_t n, double conf) {
    if (!returns || n == 0 || conf <= 0.0 || conf >= 1.0) return 0.0;
    /* historical VaR, in-place sort ok for paper */
    /* qsort omitted: freestanding, caller guarantees order */
    size_t idx = (size_t)((1.0 - conf) * n);
    if (idx >= n) idx = n - 1;
    return -returns[idx];
}
