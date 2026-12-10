#include <stdint.h>

void matrix_mul(uint64_t *r, const uint64_t *a, const uint64_t *b, int n) {
    for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) {
        uint64_t s = 0;
        for (int k = 0; k < n; k++) s += a[i*n+k] * b[k*n+j];
        r[i*n+j] = s;
    }
}

void matrix_exp(uint64_t *r, const uint64_t *a, uint64_t e, int n) {
    uint64_t t[16], tmp[16];
    for (int i = 0; i < n*n; i++) r[i] = (i%n == i/n ? 1 : 0);
    for (int i = 0; i < n*n; i++) t[i] = a[i];
    while (e) {
        if (e & 1) { matrix_mul(tmp, r, t, n); for (int i=0;i<n*n;i++) r[i]=tmp[i]; }
        matrix_mul(tmp, t, t, n); for (int i=0;i<n*n;i++) t[i]=tmp[i];
        e >>= 1;
    }
}
