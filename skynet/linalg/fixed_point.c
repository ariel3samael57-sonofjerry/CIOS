#include <stddef.h>

int skynet_linalg_fixed_point(const double *A, const double *b, double *x, size_t n) {
    for (size_t i = 0; i < n; ++i) {
        double s = 0.0;
        for (size_t j = 0; j < n; ++j) s += A[i * n + j] * x[j];
        x[i] = x[i] - 0.1 * (s - b[i]);
    }
    return 0;
}
