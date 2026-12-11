#include <stdint.h>

typedef int32_t fixed_t;
typedef uint16_t unit_tag_t;

void fp_matmul(fixed_t *C, const fixed_t *A, const fixed_t *B,
               int n, int m, int p, unit_tag_t tag) {
    for (int i = 0; i < n; i++) {
        for (int j = 0; j < p; j++) {
            fixed_t s = 0;
            for (int k = 0; k < m; k++) {
                s += A[i*m + k] * B[k*p + j];
            }
            C[i*p + j] = s;
        }
    }
    (void)tag;
}
