#include <stddef.h>
void seal_matmul(int *restrict c, const int *restrict a, const int *restrict b, size_t n) {
    for (size_t i = 0; i < n; ++i)
        for (size_t j = 0; j < n; ++j) {
            int s = 0;
            for (size_t k = 0; k < n; ++k)
                s += a[i * n + k] * b[k * n + j];
            c[i * n + j] = s;
        }
}
