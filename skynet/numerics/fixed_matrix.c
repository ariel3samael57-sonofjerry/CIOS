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
