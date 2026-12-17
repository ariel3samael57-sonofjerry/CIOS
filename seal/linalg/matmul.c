#include <stddef.h>

void seal_linalg_matmul(double *restrict c, const double *restrict a,
                        const double *restrict b, size_t n) {
    for (size_t i = 0; i < n; i++) {
        for (size_t j = 0; j < n; j++) {
            double s = 0.0;
            for (size_t k = 0; k < n; k++)
                s += a[i * n + k] * b[k * n + j];
            c[i * n + j] = s;
        }
    }
}
#include <stddef.h>

void seal_matmul(const double *a, const double *b, double *c, size_t n) {
    for (size_t i = 0; i < n; ++i) {
        for (size_t j = 0; j < n; ++j) {
            double s = 0.0;
            for (size_t k = 0; k < n; ++k) {
                s += a[i * n + k] * b[k * n + j];
            }
            c[i * n + j] = s;
        }
    }
}
#include <stdint.h>

void seal_matmul_f64(const double *a, const double *b, double *c,
                     uint32_t m, uint32_t n, uint32_t p) {
    for (uint32_t i = 0; i < m; i++) {
        for (uint32_t j = 0; j < p; j++) {
            double s = 0.0;
            for (uint32_t k = 0; k < n; k++) {
                s += a[i * n + k] * b[k * p + j];
            }
            c[i * p + j] = s;
        }
    }
}
