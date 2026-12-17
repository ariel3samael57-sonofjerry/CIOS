#include <stddef.h>

double seal_dot(const double *u, const double *v, size_t n) {
    double s = 0.0;
    for(size_t i = 0; i < n; i++) {
        s += u[i] * v[i];
    }
    return s;
}

double seal_dot_product(const double *a, const double *b, size_t n) {
    double s = 0.0;
    for (size_t i = 0; i < n; ++i) {
        s += a[i] * b[i];
    }
    return s;
}
double seal_linalg_dot(const double *a, const double *b, unsigned n) {
    double s = 0.0;
    for (unsigned i = 0; i < n; i++) s += a[i] * b[i];
    return s;
}
#include <stddef.h>

double seal_dot(const double *a, const double *b, size_t n) {
    double s = 0.0;
    for (size_t i = 0; i < n; ++i)
        s += a[i] * b[i];
    return s;
}
