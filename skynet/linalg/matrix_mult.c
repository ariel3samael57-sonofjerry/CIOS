#include <stdint.h>

void skynet_matmul_f32(const float *a, const float *b, float *c,
                       uint32_t m, uint32_t n, uint32_t k) {
    for (uint32_t i = 0; i < m; i++) {
        for (uint32_t j = 0; j < n; j++) {
            float s = 0.0f;
            for (uint32_t p = 0; p < k; p++) {
                s += a[i * k + p] * b[p * n + j];
            }
            c[i * n + j] = s;
        }
    }
}
