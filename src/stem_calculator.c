#include <stdint.h>

static int32_t mat_mul(const int32_t *a, const int32_t *b, int32_t *c, int n) {
    for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) {
        c[i*n+j] = 0;
        for (int k = 0; k < n; k++) c[i*n+j] += a[i*n+k] * b[k*n+j];
    }
    return 0;
}

int stem_calc_seal_linalg(const int32_t *in, int32_t *out, int n) {
    return mat_mul(in, in, out, n);
}
