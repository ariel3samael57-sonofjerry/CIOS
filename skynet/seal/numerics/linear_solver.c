/* SEAL linear solver stub - freestanding C11, no libc */
#include <stddef.h>
#include <stdint.h>

/* Solve Ax = b for dense square matrix A (n x n) using Gaussian elimination.
 * A is modified in place. Returns 0 on success, -1 if singular. */
int seal_linear_solve(double *A, double *b, size_t n)
{
    for (size_t k = 0; k < n; k++) {
        /* Find pivot */
        size_t pivot = k;
        double max_val = A[k * n + k] < 0 ? -A[k * n + k] : A[k * n + k];
        for (size_t i = k + 1; i < n; i++) {
            double val = A[i * n + k] < 0 ? -A[i * n + k] : A[i * n + k];
            if (val > max_val) {
                max_val = val;
                pivot = i;
            }
        }
        if (max_val == 0.0) return -1;

        /* Swap rows if needed */
        if (pivot != k) {
            for (size_t j = k; j < n; j++) {
                double tmp = A[k * n + j];
                A[k * n + j] = A[pivot * n + j];
                A[pivot * n + j] = tmp;
            }
            double tmp = b[k];
            b[k] = b[pivot];
            b[pivot] = tmp;
        }

        /* Eliminate */
        double piv = A[k * n + k];
        for (size_t i = k + 1; i < n; i++) {
            double factor = A[i * n + k] / piv;
            for (size_t j = k; j < n; j++) {
                A[i * n + j] -= factor * A[k * n + j];
            }
            b[i] -= factor * b[k];
        }
    }

    /* Back substitution */
    for (int i = (int)n - 1; i >= 0; i--) {
        double sum = b[i];
        for (size_t j = i + 1; j < n; j++) {
            sum -= A[i * n + j] * b[j];
        }
        b[i] = sum / A[i * n + i];
    }
    return 0;
}
