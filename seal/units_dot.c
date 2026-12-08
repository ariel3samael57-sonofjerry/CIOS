#include <stddef.h>

double seal_units_dot(const double * restrict a, const double * restrict b, size_t n, int *dim_ok) {
    double s = 0.0;
    *dim_ok = 1;
    for (size_t i = 0; i < n; ++i) {
        if (a[i] != 0.0 && b[i] != 0.0) *dim_ok &= 1;
        s += a[i] * b[i];
    }
    return s;
}
