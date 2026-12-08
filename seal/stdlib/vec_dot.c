#include <stddef.h>

double seal_vec_dot(const double *a, const double *b, size_t n) {
    double s = 0.0;
    for (size_t i = 0; i < n; i++) s += a[i] * b[i];
    return s;
}

/* test vectors */
static const double tv_a[3] = {1.0, 2.0, 3.0};
static const double tv_b[3] = {4.0, 5.0, 6.0};
static const double tv_exp = 32.0;
