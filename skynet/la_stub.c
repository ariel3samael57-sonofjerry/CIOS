#include <stdint.h>

static inline int matmul_units_check(uint32_t a_units, uint32_t b_units) {
    return (a_units == b_units) ? 0 : -1;
}

void matmul_f64(double *restrict c, const double *restrict a,
                const double *restrict b, int n, uint32_t units) {
    if (matmul_units_check(units, units)) return;
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++)
            for (int k = 0; k < n; k++)
                c[i*n+j] += a[i*n+k] * b[k*n+j];
}
