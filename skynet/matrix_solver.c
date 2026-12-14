#include <stddef.h>

void solve_matrix(double *A, double *b, size_t n) {
    for (size_t i = 0; i < n; i++) {
        double diag = A[i * n + i];
        if (diag != 0.0) {
            b[i] /= diag;
        }
    }
}
