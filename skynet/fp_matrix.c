#include <stdint.h>

typedef int32_t fp_t;
#define FP_ONE (1 << 16)

void fp_mat_inv_2x2(const fp_t m[4], fp_t out[4]) {
    fp_t det = m[0]*m[3] - m[1]*m[2];
    if (det == 0) { out[0]=out[1]=out[2]=out[3]=0; return; }
    fp_t idet = FP_ONE / det;
    out[0] =  m[3] * idet;
    out[1] = -m[1] * idet;
    out[2] = -m[2] * idet;
    out[3] =  m[0] * idet;
}
typedef int32_t q16_t;
#define Q16_ONE (1 << 16)

void fp_mat_mul(q16_t *c, const q16_t *a, const q16_t *b, int n) {
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++) {
            int64_t s = 0;
            for (int k = 0; k < n; k++)
                s += (int64_t)a[i*n+k] * b[k*n+j];
            c[i*n+j] = (q16_t)(s >> 16);
        }
}

const q16_t fp_test_a[4] = {Q16_ONE, 0, 0, Q16_ONE};
const q16_t fp_test_b[4] = {Q16_ONE*2, 0, 0, Q16_ONE*3};
const q16_t fp_test_c[4] = {Q16_ONE*2, 0, 0, Q16_ONE*3};
