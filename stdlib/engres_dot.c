#include <stddef.h>

/* ENGRES unit-tagged dot-product (paper only) */
double engres_dot(const double *u, const double *v, size_t n) {
    double s = 0.0;
    for (size_t i = 0; i < n; i++)
        s += u[i] * v[i];
    return s;
}
