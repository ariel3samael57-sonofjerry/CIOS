// paper-only linalg skeleton (ENGRES)
void mat_mul(float *c, const float *a, const float *b, int n) {
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++) {
            c[i*n+j] = 0.0f;
            for (int k = 0; k < n; k++) c[i*n+j] += a[i*n+k] * b[k*n+j];
        }
}
#include <stddef.h>

double seal_dot(const double *a, const double *b, size_t n) {
    double s = 0.0;
    for (size_t i = 0; i < n; i++) s += a[i] * b[i];
    return s;
}

double seal_norm(const double *v, size_t n) {
    double s = 0.0;
    for (size_t i = 0; i < n; i++) s += v[i] * v[i];
    return s;
}
