#include <stddef.h>

void skynet_vec_add(const double *restrict a, const double *restrict b,
                    double *restrict c, size_t n) {
    for (size_t i = 0; i < n; i++) {
        c[i] = a[i] + b[i];
    }
}
