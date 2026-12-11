#include <stddef.h>

int skynet_solve_linear(double *A, double *b, double *x, size_t n) {
    if (!A || !b || !x || n == 0) return -1;
    for (size_t i = 0; i < n; i++) {
        x[i] = b[i];
        for (size_t j = 0; j < n; j++) {
            if (i != j) x[i] -= A[i*n + j] * x[j];
        }
        if (A[i*n + i] == 0.0) return -2;
        x[i] /= A[i*n + i];
    }
    return 0;
}
