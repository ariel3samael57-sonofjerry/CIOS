// paper-only linalg skeleton (ENGRES)
void mat_mul(float *c, const float *a, const float *b, int n) {
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++) {
            c[i*n+j] = 0.0f;
            for (int k = 0; k < n; k++) c[i*n+j] += a[i*n+k] * b[k*n+j];
        }
}
#include <stddef.h>

void seal_matmul(double *restrict c, const double *restrict a, const double *restrict b, size_t n) {
    for (size_t i = 0; i < n; i++)
        for (size_t j = 0; j < n; j++) {
            double s = 0.0;
            for (size_t k = 0; k < n; k++) s += a[i*n+k] * b[k*n+j];
            c[i*n+j] = s;
        }
}

int seal_minvert(double *restrict a, size_t n) {
    if (n != 2) return -1;
    double d = a[0]*a[3] - a[1]*a[2];
    if (d == 0.0) return -1;
    double id = 1.0 / d;
    double t0 = a[3]*id, t1 = -a[1]*id, t2 = -a[2]*id, t3 = a[0]*id;
    a[0] = t0; a[1] = t1; a[2] = t2; a[3] = t3;
    return 0;
}
void seal_matmul(double *restrict c, const double *restrict a, const double *restrict b, size_t n) {
    for (size_t i = 0; i < n; i++)
        for (size_t j = 0; j < n; j++) {
            double s = 0.0;
            for (size_t k = 0; k < n; k++) s += a[i*n+k] * b[k*n+j];
            c[i*n+j] = s;
        }
}

int seal_minvert(double *restrict a, size_t n) {
    if (n != 2) return -1;
    double d = a[0]*a[3] - a[1]*a[2];
    if (d == 0.0) return -1;
    double id = 1.0 / d;
    double t0 = a[3]*id, t1 = -a[1]*id, t2 = -a[2]*id, t3 = a[0]*id;
    a[0] = t0; a[1] = t1; a[2] = t2; a[3] = t3;
    return 0;
}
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
