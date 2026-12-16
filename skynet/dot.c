#include <stddef.h>

double skynet_dot(const double *a, const double *b, size_t n) {
    double r = 0.0;
    for (size_t i = 0; i < n; ++i) r += a[i] * b[i];
    return r;
}
