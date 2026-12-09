#include <stdint.h>
typedef int64_t fixed_t;
void skynet_linalg_fixed_matmul(fixed_t *restrict c, const fixed_t *restrict a, const fixed_t *restrict b, int n) {
    for (int i = 0; i < n; ++i)
        for (int j = 0; j < n; ++j) {
            fixed_t s = 0;
            for (int k = 0; k < n; ++k)
                s += a[i*n+k] * b[k*n+j];
            c[i*n+j] = s;
        }
}
