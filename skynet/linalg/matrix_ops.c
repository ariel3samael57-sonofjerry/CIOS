#include <stdint.h>

void mat_mul_f32(const float *a, const float *b, float *c,
                 uint32_t m, uint32_t n, uint32_t p) {
    for (uint32_t i = 0; i < m; i++) {
        for (uint32_t j = 0; j < p; j++) {
            float s = 0.0f;
            for (uint32_t k = 0; k < n; k++)
                s += a[i*n + k] * b[k*p + j];
            c[i*p + j] = s;
        }
    }
}
