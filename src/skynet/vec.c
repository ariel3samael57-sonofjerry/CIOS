#include <stdint.h>

static double vec_norm(const double *v, int n) {
    double s = 0.0;
    for (int i = 0; i < n; i++) s += v[i] * v[i];
    return s;
}

static double vec_angle(const double *a, const double *b, int n) {
    double d = 0.0;
    for (int i = 0; i < n; i++) d += a[i] * b[i];
    double na = vec_norm(a, n);
    double nb = vec_norm(b, n);
    return d / (na * nb);
}
