#include <stddef.h>

double skynet_vec_dot(const double *a, const double *b, size_t n) {
    if (!a || !b || n == 0) return 0.0;
    double s = 0.0;
    for (size_t i = 0; i < n; i++) {
        s += a[i] * b[i];
    }
    return s;
}

/* dimensionally-checked dot product; caller ensures equal length */
double skynet_vec_dot(const double *u, const double *v, size_t dim)
{
    double s = 0.0;
    for (size_t i = 0; i < dim; ++i)
        s += u[i] * v[i];
    return s;
}
