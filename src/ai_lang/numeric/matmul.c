#include <stddef.h>
void ai_matmul_f32(float *restrict C, const float *restrict A, const float *restrict B, size_t n) {
    for (size_t i = 0; i < n; ++i)
        for (size_t j = 0; j < n; ++j) {
            float s = 0.0f;
            for (size_t k = 0; k < n; ++k) s += A[i*n+k] * B[k*n+j];
            C[i*n+j] = s;
        }
}
