#include <stdint.h>

void fixed_matrix_mul(int64_t *C, const int64_t *A, const int64_t *B, int n, int shift) {
    for (int i = 0; i < n; i++) {
        for (int j = 0; j < n; j++) {
            int64_t sum = 0;
            for (int k = 0; k < n; k++) {
                sum += A[i*n + k] * B[k*n + j];
            }
            C[i*n + j] = sum >> shift;
        }
    }
}
#include <stdint.h>

void skynet_fixed_matrix_multiply(int64_t * restrict c, const int64_t * restrict a, const int64_t * restrict b, int n) {
    for (int i = 0; i < n; i++) {
        for (int j = 0; j < n; j++) {
            int64_t s = 0;
            for (int k = 0; k < n; k++) {
                s += a[i*n + k] * b[k*n + j];
            }
            c[i*n + j] = s >> 32;
        }
    }
}
#include <stdint.h>

void skynet_fixed_matrix_mult(int32_t *r, const int32_t *a, const int32_t *b, int n) {
    for (int i = 0; i < n; i++) {
        for (int j = 0; j < n; j++) {
            int64_t s = 0;
            for (int k = 0; k < n; k++) s += (int64_t)a[i*n+k] * b[k*n+j];
            r[i*n+j] = (int32_t)(s >> 16);
        }
    }
}
