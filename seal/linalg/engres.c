#include <stddef.h>

double seal_vec_dot(const double *a, const double *b, size_t n) {
    double s = 0.0;
    for (size_t i = 0; i < n; i++) s += a[i] * b[i];
    return s;
}

double seal_vec_norm2(const double *v, size_t n) {
    return seal_vec_dot(v, v, n);
}
