#include <stddef.h>

void tensor_contract(const float * restrict a, const float * restrict b,
                     float * restrict c, size_t n) {
    for (size_t i = 0; i < n; ++i) {
        float s = 0.0f;
        for (size_t k = 0; k < n; ++k) {
            s += a[i * n + k] * b[k * n + i];
        }
        c[i] = s;
    }
}
