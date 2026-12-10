#include <stddef.h>

static double tail_dep(const double *x, const double *y, size_t n, double q) {
    size_t cnt = 0, both = 0;
    for (size_t i = 0; i < n; i++) {
        if (x[i] <= q) {
            cnt++;
            if (y[i] <= q) both++;
        }
    }
    return cnt ? (double)both / cnt : 0.0;
}

void tail_matrix(const double *rets, size_t n, size_t m, double q, double *out) {
    for (size_t i = 0; i < m; i++)
        for (size_t j = 0; j < m; j++)
            out[i*m + j] = tail_dep(rets + i*n, rets + j*n, n, q);
}
